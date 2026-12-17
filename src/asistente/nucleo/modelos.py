"""Modelos de datos que circulan entre los componentes de la sesión en directo.

Son clases inmutables y sin dependencias de ningún proveedor: los motores de ASR,
diarización o LLM traducen sus formatos propios a estas clases en su adaptador.
Todos los tiempos están en segundos de audio desde el inicio de la sesión.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum

import numpy as np

FRECUENCIA_MUESTREO = 16_000
"""Formato de trabajo de todo el sistema: 16 kHz, mono (igual que el dataset)."""


class Rol(StrEnum):
    ENTREVISTADOR = "entrevistador"
    ENTREVISTADO = "entrevistado"
    DESCONOCIDO = "desconocido"


@dataclass(frozen=True)
class BloqueAudio:
    """Trozo de audio mono en float32 [-1, 1] a 16 kHz."""

    muestras: np.ndarray
    inicio: float
    """Instante de audio (s) de la primera muestra."""

    @property
    def duracion(self) -> float:
        return len(self.muestras) / FRECUENCIA_MUESTREO

    @property
    def fin(self) -> float:
        return self.inicio + self.duracion


@dataclass(frozen=True)
class Palabra:
    texto: str
    inicio: float
    fin: float
    confianza: float = 1.0


@dataclass(frozen=True)
class EventoASR:
    """Salida incremental del ASR.

    `confirmado=False` es texto parcial que puede cambiar; `confirmado=True` es definitivo.
    Un evento confirmado nunca se retracta (contrato del puerto `MotorASR`).
    """

    texto: str
    inicio: float
    fin: float
    confirmado: bool
    palabras: tuple[Palabra, ...] = ()
    confianza: float = 1.0


@dataclass(frozen=True)
class TurnoHablante:
    """Intervalo en el que habla un hablante según el diarizador."""

    hablante: str
    inicio: float
    fin: float
    rol: Rol = Rol.DESCONOCIDO


@dataclass(frozen=True)
class Segmento:
    """Unidad de transcripción que se guarda y se muestra: texto + hablante + tiempos."""

    texto: str
    inicio: float
    fin: float
    hablante: str
    rol: Rol
    confianza: float
    confirmado: bool = True


@dataclass(frozen=True)
class Mensaje:
    """Mensaje para un LLM (formato de chat genérico)."""

    rol: str  # "system" | "user" | "assistant"
    contenido: str


@dataclass(frozen=True)
class RespuestaLLM:
    texto: str
    tokens_entrada: int
    tokens_salida: int
    modelo: str
    segundos: float
    coste_eur: float = 0.0


@dataclass(frozen=True)
class ResultadoBusqueda:
    id: str
    texto: str
    distancia: float
    metadatos: dict = field(default_factory=dict)
