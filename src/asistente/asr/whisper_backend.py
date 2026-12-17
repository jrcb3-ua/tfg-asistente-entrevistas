"""Acceso a faster-whisper compartido por los adaptadores (modelos cacheados por proceso)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..nucleo.modelos import Palabra

_MODELOS: dict = {}


def dispositivo_por_defecto() -> str:
    try:
        import ctranslate2

        return "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
    except Exception:  # pragma: no cover - sin ctranslate2 instalado
        return "cpu"


@dataclass
class TranscriptorWhisper:
    """Función `audio -> (palabras con tiempos relativos al audio, texto)` sobre faster-whisper.

    Se separa de la lógica de streaming para poder probar esa lógica con un transcriptor falso.
    """

    modelo: str = "large-v3-turbo"
    dispositivo: str | None = None
    haz: int = 5
    vad: bool = True

    def __post_init__(self):
        try:
            # Cargar PyTorch antes deja en memoria cuBLAS/cuDNN de sus paquetes de NVIDIA, que
            # CTranslate2 reutiliza (refuerzo del entrypoint de Docker).
            import torch  # noqa: F401
        except ImportError:
            pass
        from faster_whisper import WhisperModel

        self.dispositivo = self.dispositivo or dispositivo_por_defecto()
        clave = (self.modelo, self.dispositivo)
        if clave not in _MODELOS:
            tipo = "float16" if self.dispositivo == "cuda" else "int8"
            _MODELOS[clave] = WhisperModel(self.modelo, device=self.dispositivo, compute_type=tipo)
        self._w = _MODELOS[clave]
        # Calentamiento: la primera llamada en GPU reserva memoria y compila kernels.
        self(np.zeros(16000, dtype=np.float32))

    def __call__(self, audio: np.ndarray, contexto: str = "") -> list[Palabra]:
        segmentos, _ = self._w.transcribe(
            audio,
            language="es",
            beam_size=self.haz,
            word_timestamps=True,
            vad_filter=self.vad,
            condition_on_previous_text=False,
            initial_prompt=contexto or None,
        )
        return [
            Palabra(w.word.strip(), float(w.start), float(w.end), float(w.probability))
            for s in segmentos
            for w in (s.words or [])
            if w.word.strip()
        ]
