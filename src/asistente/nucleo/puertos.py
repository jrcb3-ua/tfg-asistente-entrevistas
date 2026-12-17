"""Puertos (interfaces) de la arquitectura hexagonal del asistente.

Cada proveedor externo (micrófono, ASR, diarización, LLM, embeddings, base vectorial)
se usa SOLO a través de estos contratos. Cambiar de proveedor —p. ej. de un LLM local
a uno en la nube— consiste en escribir otro adaptador y seleccionarlo en la
configuración, sin tocar el orquestador ni la interfaz (RNF-02).

Las implementaciones simuladas (fakes) de `asistente.nucleo.fakes` cumplen estos
contratos y se usan en los tests.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Sequence
from typing import Protocol, runtime_checkable

import numpy as np

from .modelos import BloqueAudio, EventoASR, Mensaje, RespuestaLLM, ResultadoBusqueda, TurnoHablante


@runtime_checkable
class FuenteAudio(Protocol):
    """Produce bloques de audio de 16 kHz mono en orden y sin huecos.

    Contrato:
    - `bloques()` es un iterador asíncrono; el instante `inicio` de cada bloque es
      igual al `fin` del anterior.
    - Una fuente en tiempo real entrega cada bloque cuando "ha sonado" (no antes).
    - `cerrar()` detiene la captura; el iterador termina limpiamente.
    """

    def bloques(self) -> AsyncIterator[BloqueAudio]: ...

    async def cerrar(self) -> None: ...


@runtime_checkable
class MotorASR(Protocol):
    """Reconocimiento de voz en streaming.

    Contrato:
    - `procesar()` recibe bloques consecutivos y devuelve los eventos nuevos (puede ser una lista vacía).
    - Los eventos parciales pueden sustituirse por otros; los confirmados son definitivos
      y no se solapan entre sí.
    - `finalizar()` vacía el búfer y confirma el texto pendiente.
    - Es síncrono y potencialmente costoso: el orquestador lo ejecuta fuera del bucle de eventos.
    """

    nombre: str

    def procesar(self, bloque: BloqueAudio) -> list[EventoASR]: ...

    def finalizar(self) -> list[EventoASR]: ...


@runtime_checkable
class Diarizador(Protocol):
    """Diarización en línea: quién habla y cuándo.

    Contrato:
    - `registrar_huella()` (opcional, puede no hacer nada) recibe unos segundos de la voz
      del entrevistador para fijar su rol.
    - `procesar()` devuelve los turnos nuevos o actualizados hasta el instante del bloque.
    - `finalizar()` devuelve los turnos pendientes.
    """

    nombre: str

    def registrar_huella(self, audio: np.ndarray) -> None: ...

    def procesar(self, bloque: BloqueAudio) -> list[TurnoHablante]: ...

    def finalizar(self) -> list[TurnoHablante]: ...


@runtime_checkable
class ProveedorLLM(Protocol):
    """Modelo de lenguaje (local por defecto; en la nube solo como conector opcional, RNF-03)."""

    nombre: str
    es_local: bool

    async def generar(
        self, mensajes: Sequence[Mensaje], max_tokens: int, temperatura: float = 0.2
    ) -> RespuestaLLM: ...


@runtime_checkable
class ProveedorEmbeddings(Protocol):
    nombre: str
    dimension: int

    def embeber(self, textos: Sequence[str]) -> np.ndarray:
        """Devuelve una matriz (n, dimension) float32 con vectores normalizados (norma 1)."""
        ...


@runtime_checkable
class AlmacenVectorial(Protocol):
    """Almacén de vectores con metadatos y filtro por entrevista.

    Contrato:
    - `buscar()` devuelve los k más cercanos por distancia coseno, solo de la entrevista indicada.
    - `borrar_entrevista()` elimina todo lo de una entrevista (derecho de supresión, RF-43).
    """

    def anadir(
        self,
        entrevista_id: int,
        ids: Sequence[str],
        textos: Sequence[str],
        vectores: np.ndarray,
        metadatos: Sequence[dict] | None = None,
    ) -> None: ...

    def buscar(self, entrevista_id: int, vector: np.ndarray, k: int = 5) -> list[ResultadoBusqueda]: ...

    def borrar_entrevista(self, entrevista_id: int) -> None: ...


__all__ = [
    "AlmacenVectorial",
    "Diarizador",
    "FuenteAudio",
    "MotorASR",
    "ProveedorEmbeddings",
    "ProveedorLLM",
]
