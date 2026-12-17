"""Registro de motores evaluables por nombre (tarjetas 1.3, 1.1 y 1.2).

Cada fábrica recibe la referencia del fragmento (solo la usan los oráculos) y las opciones
del comando (`--opciones '{"clave": valor}'`), y devuelve un objeto que cumple el puerto
correspondiente. Los motores reales importan sus librerías dentro de la fábrica, para que el
banco y los tests funcionen sin ellas.
"""

from __future__ import annotations

import os
from collections.abc import Callable

from ..nucleo.fakes import ASROraculo, DiarizadorOraculo
from ..nucleo.puertos import Diarizador, MotorASR
from . import referencias as R

FabricaASR = Callable[[list[R.Turno], dict], MotorASR | None]
FabricaDiarizador = Callable[[list[R.Turno], dict], Diarizador | None]

DIR_MODELOS = os.environ.get("ASISTENTE_MODELOS", "/modelos")


# --- ASR (tarjeta 1.1) ---
def _whisper(op: dict, modelo: str):
    from ..asr.whisper_backend import TranscriptorWhisper

    return TranscriptorWhisper(
        modelo=op.get("modelo", modelo), haz=op.get("haz", 5), vad=op.get("vad_whisper", True)
    )


def _whisper_la(modelo: str) -> FabricaASR:
    def fabrica(ref, op):
        from ..asr.local_agreement import WhisperLocalAgreement

        return WhisperLocalAgreement(
            _whisper(op, modelo),
            nombre=f"whisper-la{op.get('n', 2)}-{op.get('modelo', modelo)}",
            n=op.get("n", 2),
            paso_s=op.get("paso_s", 1.0),
            max_bufer_s=op.get("max_bufer_s", 15.0),
        )

    return fabrica


def _whisper_vad(modelo: str) -> FabricaASR:
    def fabrica(ref, op):
        from ..asr.vad_enunciados import WhisperPorEnunciados, detector_silero

        return WhisperPorEnunciados(
            _whisper({**op, "vad_whisper": False}, modelo),
            detector_silero(),
            nombre=f"whisper-vad-{op.get('modelo', modelo)}",
            silencio_s=op.get("silencio_s", 0.6),
            max_s=op.get("max_s", 15.0),
        )

    return fabrica


def _vosk(modelo: str) -> FabricaASR:
    def fabrica(ref, op):
        from ..asr.vosk_asr import VoskASR

        ruta = op.get("ruta_vosk", f"{DIR_MODELOS}/vosk/{modelo}")
        return VoskASR(ruta, nombre=f"vosk-{modelo}")

    return fabrica


MOTORES_ASR: dict[str, FabricaASR] = {
    # Oráculo: reproduce la referencia. Sirve para validar el banco (WER = 0) y medir su sobrecoste.
    "oraculo": lambda ref, op: ASROraculo(
        R.palabras_aproximadas(ref), retraso=op.get("retraso_oraculo", 0.5)
    ),
    # Sin ASR: para medir solo la diarización.
    "ninguno": lambda ref, op: None,
    "whisper-la2-turbo": _whisper_la("large-v3-turbo"),
    "whisper-la2-large-v3": _whisper_la("large-v3"),
    "whisper-la2-small": _whisper_la("small"),
    "whisper-vad-turbo": _whisper_vad("large-v3-turbo"),
    "vosk-es-0.42": _vosk("vosk-model-es-0.42"),
    "vosk-small-es-0.42": _vosk("vosk-model-small-es-0.42"),
}


# --- Diarización (tarjeta 1.2) ---
def _en_linea(clase: str) -> FabricaDiarizador:
    def fabrica(ref, op):
        from ..asr.vad_enunciados import detector_silero
        from ..diarizacion import en_linea as D

        comun = dict(
            paso_s=op.get("paso_diar_s", 0.5),
            ventana_s=op.get("ventana_s", 1.5),
            adelanto=op.get("adelanto", 1),
        )
        ext, vad = D.extractor_wespeaker(), detector_silero()
        if clase == "huella":
            return D.DiarizadorHuella(ext, vad, umbral=op.get("umbral_huella", 0.4), **comun)
        return D.DiarizadorAgrupamiento(ext, vad, umbral_nuevo=op.get("umbral_nuevo", 0.3), **comun)

    return fabrica


def _offline(ref, op):
    from ..diarizacion.en_linea import DiarizadorFueraDeLinea

    return DiarizadorFueraDeLinea()


DIARIZADORES: dict[str, FabricaDiarizador] = {
    "ninguno": lambda ref, op: None,
    "oraculo": lambda ref, op: DiarizadorOraculo(
        R.a_turnos_hablante(ref), retraso=op.get("retraso_oraculo", 0.5), rol_entrevistador="ENTREVISTADOR"
    ),
    "huella": _en_linea("huella"),
    "agrupamiento": _en_linea("agrupamiento"),
    "pyannote-offline": _offline,
}


def registrar_asr(nombre: str, fabrica: FabricaASR) -> None:
    MOTORES_ASR[nombre] = fabrica


def registrar_diarizador(nombre: str, fabrica: FabricaDiarizador) -> None:
    DIARIZADORES[nombre] = fabrica
