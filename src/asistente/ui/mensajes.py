"""Esquema de mensajes del canal en tiempo real backend → interfaz (WebSocket, ADR-005).

Todos los mensajes son JSON con un campo `tipo` que los distingue. Versión del esquema: 1.
La interfaz debe ignorar los tipos que no conozca (compatibilidad hacia delante).

Ejemplo:
    {"tipo": "segmento", "v": 1, "id": "s-12", "texto": "en 2019 cambié de empresa",
     "inicio": 723.4, "fin": 726.1, "rol": "entrevistado", "confirmado": false, "confianza": 0.83}
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, Field, TypeAdapter

VERSION_ESQUEMA = 1


class _Base(BaseModel):
    v: int = VERSION_ESQUEMA


class MensajeSegmento(_Base):
    """Texto transcrito. Un parcial con el mismo `id` se sustituye; un confirmado es definitivo."""

    tipo: Literal["segmento"] = "segmento"
    id: str
    texto: str
    inicio: float
    fin: float
    rol: Literal["entrevistador", "entrevistado", "desconocido"]
    hablante: str = ""
    confirmado: bool
    confianza: float = 1.0


class MensajeSugerencia(_Base):
    """Pregunta sugerida (RF-19/RF-20). Se muestra en grande; la justificación es opcional en pantalla."""

    tipo: Literal["sugerencia"] = "sugerencia"
    id: str
    texto: str
    justificacion: str
    fuentes: list[str] = Field(default_factory=list, description="IDs de segmentos o de fragmentos")
    estado: Literal["mostrada", "fijada", "usada", "descartada"] = "mostrada"


class MensajeTema(_Base):
    """Cambio de estado de un tema del guion (panel lateral con checks, RF-22/RF-30)."""

    tipo: Literal["tema"] = "tema"
    id: str
    titulo: str
    estado: Literal["pendiente", "cubierto"]


class MensajeResumen(_Base):
    """Resumen de bloque o global actualizado (RF-16/RF-17)."""

    tipo: Literal["resumen"] = "resumen"
    ambito: Literal["bloque", "global"]
    bloque_id: str | None = None
    texto: str


class MensajeEstado(_Base):
    """Estado de la sesión: grabando, latencias, avisos (p. ej. el LLM va con retraso)."""

    tipo: Literal["estado"] = "estado"
    grabando: bool
    t_audio: float
    latencia_asr_s: float | None = None
    aviso: str | None = None


MensajeServidor = Annotated[
    MensajeSegmento | MensajeSugerencia | MensajeTema | MensajeResumen | MensajeEstado,
    Field(discriminator="tipo"),
]
ADAPTADOR = TypeAdapter(MensajeServidor)


class AccionSugerencia(BaseModel):
    """Mensaje interfaz → backend: el entrevistador fija, usa o descarta una sugerencia (RF-27)."""

    tipo: Literal["accion_sugerencia"] = "accion_sugerencia"
    id: str
    accion: Literal["fijar", "usar", "descartar"]


def a_json(mensaje: BaseModel) -> str:
    return mensaje.model_dump_json()


def desde_json(texto: str) -> MensajeServidor:
    return ADAPTADOR.validate_json(texto)
