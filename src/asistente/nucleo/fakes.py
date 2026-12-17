"""Implementaciones simuladas (fakes) de los puertos, para tests y para probar el flujo sin modelos.

- `ASROraculo` y `DiarizadorOraculo` reproducen una referencia conocida al ritmo del audio,
  con un retraso configurable: permiten validar el banco de evaluación (WER = 0, DER = 0
  y latencia ≈ retraso) sin depender de ningún modelo.
- `LLMFalso` responde de forma determinista con una espera configurable: sirve para
  comprobar que un LLM lento no bloquea la transcripción (RNF-05).
- `EmbeddingsHash` genera vectores deterministas por *hashing* de palabras (textos con
  palabras en común quedan cerca), y `AlmacenMemoria` busca por fuerza bruta.
"""

from __future__ import annotations

import asyncio
import hashlib
import re
import time
from collections.abc import Sequence

import numpy as np

from .modelos import (
    BloqueAudio,
    EventoASR,
    Mensaje,
    Palabra,
    RespuestaLLM,
    ResultadoBusqueda,
    Rol,
    TurnoHablante,
)


class ASROraculo:
    """Emite como confirmadas las palabras de referencia cuyo final ya ha sonado hace `retraso` s.

    Las palabras que están sonando en el bloque actual se emiten como evento parcial.
    `coste_s` simula el tiempo de cómputo por bloque (bloqueante, como un modelo real).
    """

    def __init__(self, palabras: Sequence[Palabra], retraso: float = 0.5, coste_s: float = 0.0):
        self.nombre = "oraculo"
        self._palabras = sorted(palabras, key=lambda p: p.inicio)
        self._retraso = retraso
        self._coste = coste_s
        self._siguiente = 0

    def procesar(self, bloque: BloqueAudio) -> list[EventoASR]:
        if self._coste:
            time.sleep(self._coste)
        return self._emitir(hasta=bloque.fin - self._retraso, ahora=bloque.fin)

    def finalizar(self) -> list[EventoASR]:
        return self._emitir(hasta=float("inf"), ahora=float("inf"))

    def _emitir(self, hasta: float, ahora: float) -> list[EventoASR]:
        nuevas: list[Palabra] = []
        while self._siguiente < len(self._palabras) and self._palabras[self._siguiente].fin <= hasta:
            nuevas.append(self._palabras[self._siguiente])
            self._siguiente += 1
        eventos = []
        if nuevas:
            eventos.append(_evento(nuevas, confirmado=True))
        parciales = [p for p in self._palabras[self._siguiente :] if p.inicio < ahora]
        if parciales:
            eventos.append(_evento(parciales, confirmado=False))
        return eventos


def _evento(palabras: list[Palabra], confirmado: bool) -> EventoASR:
    return EventoASR(
        texto=" ".join(p.texto for p in palabras),
        inicio=palabras[0].inicio,
        fin=palabras[-1].fin,
        confirmado=confirmado,
        palabras=tuple(palabras),
        confianza=float(np.mean([p.confianza for p in palabras])),
    )


class DiarizadorOraculo:
    """Devuelve los turnos de referencia (recortados al instante actual) con un retraso."""

    def __init__(
        self, turnos: Sequence[TurnoHablante], retraso: float = 0.5, rol_entrevistador: str | None = None
    ):
        self.nombre = "oraculo"
        self._turnos = sorted(turnos, key=lambda t: t.inicio)
        self._retraso = retraso
        self._rol_entrevistador = rol_entrevistador
        self._emitidos = 0

    def registrar_huella(self, audio: np.ndarray) -> None:  # noqa: ARG002 - el oráculo ya conoce los roles
        return None

    def procesar(self, bloque: BloqueAudio) -> list[TurnoHablante]:
        return self._emitir(bloque.fin - self._retraso)

    def finalizar(self) -> list[TurnoHablante]:
        return self._emitir(float("inf"))

    def _emitir(self, hasta: float) -> list[TurnoHablante]:
        nuevos = []
        while self._emitidos < len(self._turnos) and self._turnos[self._emitidos].fin <= hasta:
            t = self._turnos[self._emitidos]
            rol = Rol.DESCONOCIDO
            if self._rol_entrevistador is not None:
                rol = Rol.ENTREVISTADOR if t.hablante == self._rol_entrevistador else Rol.ENTREVISTADO
            nuevos.append(TurnoHablante(t.hablante, t.inicio, t.fin, rol))
            self._emitidos += 1
        return nuevos


class LLMFalso:
    """LLM determinista: devuelve el último mensaje de usuario resumido, tras `espera_s` segundos."""

    def __init__(self, espera_s: float = 0.0, nombre: str = "llm-falso"):
        self.nombre = nombre
        self.es_local = True
        self._espera = espera_s
        self.llamadas: list[list[Mensaje]] = []

    async def generar(
        self,
        mensajes: Sequence[Mensaje],
        max_tokens: int,
        temperatura: float = 0.2,  # noqa: ARG002
    ) -> RespuestaLLM:
        t0 = time.perf_counter()
        self.llamadas.append(list(mensajes))
        if self._espera:
            await asyncio.sleep(self._espera)
        usuario = next((m.contenido for m in reversed(mensajes) if m.rol == "user"), "")
        palabras = usuario.split()
        salida = " ".join(palabras[: max(1, min(max_tokens, 30))])
        return RespuestaLLM(
            texto=f"RESUMEN: {salida}",
            tokens_entrada=sum(len(m.contenido.split()) for m in mensajes),
            tokens_salida=len(salida.split()) + 1,
            modelo=self.nombre,
            segundos=time.perf_counter() - t0,
        )


_TOKEN = re.compile(r"\w+", re.UNICODE)


class EmbeddingsHash:
    """Embeddings deterministas por *feature hashing* de palabras en minúscula."""

    def __init__(self, dimension: int = 64):
        self.nombre = "hash"
        self.dimension = dimension

    def embeber(self, textos: Sequence[str]) -> np.ndarray:
        m = np.zeros((len(textos), self.dimension), dtype=np.float32)
        for i, t in enumerate(textos):
            for palabra in _TOKEN.findall(t.lower()):
                h = int.from_bytes(hashlib.blake2b(palabra.encode(), digest_size=8).digest(), "little")
                m[i, h % self.dimension] += 1.0 if (h >> 63) == 0 else -1.0
        normas = np.linalg.norm(m, axis=1, keepdims=True)
        normas[normas == 0] = 1.0
        return m / normas


class AlmacenMemoria:
    """Almacén vectorial en memoria (fuerza bruta). Cumple el puerto `AlmacenVectorial`."""

    def __init__(self) -> None:
        self._filas: list[tuple[int, str, str, np.ndarray, dict]] = []

    def anadir(self, entrevista_id, ids, textos, vectores, metadatos=None) -> None:
        metadatos = metadatos or [{} for _ in ids]
        for i, t, v, md in zip(ids, textos, np.asarray(vectores, dtype=np.float32), metadatos, strict=True):
            self._filas.append((entrevista_id, i, t, v / (np.linalg.norm(v) or 1.0), md))

    def buscar(self, entrevista_id, vector, k=5) -> list[ResultadoBusqueda]:
        q = np.asarray(vector, dtype=np.float32)
        q = q / (np.linalg.norm(q) or 1.0)
        candidatos = [(1.0 - float(v @ q), i, t, md) for e, i, t, v, md in self._filas if e == entrevista_id]
        candidatos.sort(key=lambda c: c[0])
        return [ResultadoBusqueda(i, t, d, md) for d, i, t, md in candidatos[:k]]

    def borrar_entrevista(self, entrevista_id) -> None:
        self._filas = [f for f in self._filas if f[0] != entrevista_id]
