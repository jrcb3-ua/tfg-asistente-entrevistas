"""Orquestador de la sesión en directo.

Diseño (ver `docs/tfg/ARQUITECTURA.md`, diagrama de secuencia):

    FuenteAudio ──► cola ASR ──► [hilo] MotorASR ──┐
               └──► cola diar ─► [hilo] Diarizador ┼─► Fusionador ─► segmentos ─► salida (UI / BD)
                                                    │
                       política de bloques ◄────────┘
                               │ (put_nowait; si está llena se descarta el más antiguo)
                               ▼
                       cola LLM ─► tarea LLM (async) ─► resúmenes / sugerencias ─► salida

Garantías:
- El audio se reparte con colas sin límite entre captura y ASR/diarización (el audio no se pierde).
- ASR y diarización se ejecutan en hilos (`asyncio.to_thread`): su cómputo no bloquea el bucle.
- El LLM solo recibe trabajos mediante `put_nowait` sobre una cola acotada: un LLM lento
  nunca retrasa la transcripción (RNF-05); como mucho se descartan trabajos antiguos y se avisa.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field

from ..fusion.fusion import Fusionador
from .modelos import EventoASR, Mensaje, RespuestaLLM, Segmento
from .puertos import Diarizador, FuenteAudio, MotorASR, ProveedorLLM


@dataclass
class EventoSalida:
    """Lo que el orquestador publica, con el instante de reloj en que se produjo (para medir latencia)."""

    tipo: str  # "asr" | "turnos" | "segmento" | "llm" | "aviso"
    datos: object
    t_reloj: float = field(default_factory=time.perf_counter)


class PoliticaBloquesPorTiempo:
    """Política provisional: cierra un bloque cada `segundos` de audio (la definitiva llega en 4.1)."""

    def __init__(self, segundos: float = 60.0):
        self._segundos = segundos
        self._actual: list[Segmento] = []
        self._inicio = 0.0

    def anadir(self, segmento: Segmento) -> list[Segmento] | None:
        self._actual.append(segmento)
        if segmento.fin - self._inicio >= self._segundos:
            bloque, self._actual, self._inicio = self._actual, [], segmento.fin
            return bloque
        return None

    def cerrar(self) -> list[Segmento] | None:
        bloque, self._actual = self._actual, []
        return bloque or None


Publicar = Callable[[EventoSalida], Awaitable[None] | None]


class SesionDirecto:
    def __init__(
        self,
        fuente: FuenteAudio,
        asr: MotorASR,
        diarizador: Diarizador | None,
        publicar: Publicar,
        llm: ProveedorLLM | None = None,
        politica_bloques: PoliticaBloquesPorTiempo | None = None,
        max_trabajos_llm: int = 2,
        max_tokens_llm: int = 512,
    ):
        self.fuente, self.asr, self.diarizador, self.llm = fuente, asr, diarizador, llm
        self._publicar = publicar
        self._politica = politica_bloques or PoliticaBloquesPorTiempo()
        self._fusion = Fusionador()
        self._cola_asr: asyncio.Queue = asyncio.Queue()
        self._cola_diar: asyncio.Queue = asyncio.Queue()
        self._cola_llm: asyncio.Queue = asyncio.Queue(maxsize=max_trabajos_llm)
        self._max_tokens = max_tokens_llm
        self._t_audio = 0.0
        self.trabajos_llm_descartados = 0
        self.t_inicio_reloj: float | None = None

    async def ejecutar(self) -> None:
        self.t_inicio_reloj = time.perf_counter()
        tareas = [
            asyncio.create_task(self._captura(), name="captura"),
            asyncio.create_task(self._bucle_asr(), name="asr"),
            asyncio.create_task(self._bucle_diar(), name="diarizacion"),
        ]
        tarea_llm = asyncio.create_task(self._bucle_llm(), name="llm") if self.llm else None
        await asyncio.gather(*tareas)
        # Fin del audio: se vacían fusión y política de bloques.
        for seg in self._fusion.listos(self._t_audio, forzar=True):
            await self._segmento(seg)
        bloque = self._politica.cerrar()
        if bloque:
            self._encolar_llm(bloque)
        if tarea_llm:
            await self._cola_llm.put(None)
            await tarea_llm

    async def _emitir(self, evento: EventoSalida) -> None:
        r = self._publicar(evento)
        if asyncio.iscoroutine(r):
            await r

    async def _captura(self) -> None:
        async for bloque in self.fuente.bloques():
            await self._cola_asr.put(bloque)
            await self._cola_diar.put(bloque)
        await self._cola_asr.put(None)
        await self._cola_diar.put(None)

    async def _bucle_asr(self) -> None:
        while (bloque := await self._cola_asr.get()) is not None:
            eventos = await asyncio.to_thread(self.asr.procesar, bloque)
            self._t_audio = max(self._t_audio, bloque.fin)
            await self._eventos_asr(eventos)
        await self._eventos_asr(await asyncio.to_thread(self.asr.finalizar))

    async def _eventos_asr(self, eventos: list[EventoASR]) -> None:
        for ev in eventos:
            await self._emitir(EventoSalida("asr", ev))
            self._fusion.anadir_evento(ev)
        for seg in self._fusion.listos(self._t_audio):
            await self._segmento(seg)

    async def _bucle_diar(self) -> None:
        if self.diarizador is None:
            while await self._cola_diar.get() is not None:
                pass
            return
        while (bloque := await self._cola_diar.get()) is not None:
            await self._turnos(await asyncio.to_thread(self.diarizador.procesar, bloque))
        await self._turnos(await asyncio.to_thread(self.diarizador.finalizar))

    async def _turnos(self, turnos) -> None:
        if turnos:
            self._fusion.anadir_turnos(turnos)
            await self._emitir(EventoSalida("turnos", list(turnos)))

    async def _segmento(self, seg: Segmento) -> None:
        await self._emitir(EventoSalida("segmento", seg))
        bloque = self._politica.anadir(seg)
        if bloque:
            self._encolar_llm(bloque)

    def _encolar_llm(self, bloque: list[Segmento]) -> None:
        if self.llm is None:
            return
        if self._cola_llm.full():  # se descarta el trabajo más antiguo: prima la actualidad
            self._cola_llm.get_nowait()
            self.trabajos_llm_descartados += 1
        self._cola_llm.put_nowait(bloque)

    async def _bucle_llm(self) -> None:
        assert self.llm is not None
        while (bloque := await self._cola_llm.get()) is not None:
            texto = "\n".join(f"[{s.rol.value}] {s.texto}" for s in bloque)
            resp: RespuestaLLM = await self.llm.generar(
                [Mensaje("system", "Resume el bloque sin inventar nada."), Mensaje("user", texto)],
                max_tokens=self._max_tokens,
            )
            await self._emitir(EventoSalida("llm", resp))
