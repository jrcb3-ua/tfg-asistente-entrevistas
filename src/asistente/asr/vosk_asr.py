"""ASR en streaming con Vosk (Kaldi), familia distinta de Whisper (tarjeta 1.1).

Vosk es un reconocedor de streaming nativo: decide él mismo cuándo termina un enunciado
(`AcceptWaveform` devuelve True) y entre medias ofrece una hipótesis parcial. Funciona en CPU.
Modelos en castellano: `vosk-model-es-0.42` (grande) y `vosk-model-small-es-0.42` (pequeño),
de https://alphacephei.com/vosk/models (Apache 2.0).
"""

from __future__ import annotations

import json

import numpy as np

from ..nucleo.modelos import FRECUENCIA_MUESTREO, BloqueAudio, EventoASR, Palabra

_MODELOS: dict = {}


class VoskASR:
    def __init__(self, ruta_modelo: str, nombre: str = "vosk", parciales: bool = True):
        import vosk

        vosk.SetLogLevel(-1)
        if ruta_modelo not in _MODELOS:
            _MODELOS[ruta_modelo] = vosk.Model(ruta_modelo)
        self.nombre = nombre
        self._rec = vosk.KaldiRecognizer(_MODELOS[ruta_modelo], FRECUENCIA_MUESTREO)
        self._rec.SetWords(True)
        self._parciales = parciales
        self._t = 0.0
        self._ultimo_parcial = ""

    def procesar(self, bloque: BloqueAudio) -> list[EventoASR]:
        pcm = (np.clip(bloque.muestras, -1, 1) * 32767).astype("<i2").tobytes()
        self._t = bloque.fin
        if self._rec.AcceptWaveform(pcm):
            return self._final(self._rec.Result())
        if not self._parciales:
            return []
        texto = json.loads(self._rec.PartialResult()).get("partial", "")
        if texto and texto != self._ultimo_parcial:
            self._ultimo_parcial = texto
            return [EventoASR(texto, max(0.0, self._t - 1.0), self._t, False)]
        return []

    def finalizar(self) -> list[EventoASR]:
        return self._final(self._rec.FinalResult())

    def _final(self, crudo: str) -> list[EventoASR]:
        self._ultimo_parcial = ""
        r = json.loads(crudo).get("result", [])
        palabras = [
            Palabra(w["word"], float(w["start"]), float(w["end"]), float(w.get("conf", 1.0))) for w in r
        ]
        if not palabras:
            return []
        conf = sum(p.confianza for p in palabras) / len(palabras)
        return [
            EventoASR(
                " ".join(p.texto for p in palabras),
                palabras[0].inicio,
                palabras[-1].fin,
                True,
                tuple(palabras),
                conf,
            )
        ]
