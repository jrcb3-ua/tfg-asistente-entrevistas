"""Línea base «lo más simple que podría funcionar» (tarjeta 1.1): VAD + Whisper por enunciado.

Se acumula audio y, cada `paso_s`, un detector de voz (Silero VAD, incluido en faster-whisper)
busca el final de un enunciado: voz seguida de al menos `silencio_s` de silencio. Entonces se
transcribe solo ese enunciado y se emite como confirmado. Un enunciado que supere `max_s` se
corta en la pausa más larga disponible. No hay texto parcial.

Latencia esperada: duración del silencio de cierre + tiempo de transcripción; en monólogos
largos sin pausas, hasta `max_s`.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from ..nucleo.modelos import FRECUENCIA_MUESTREO, BloqueAudio, EventoASR, Palabra

Transcriptor = Callable[[np.ndarray, str], list[Palabra]]
DetectorVoz = Callable[[np.ndarray], list[tuple[float, float]]]  # tramos de voz en segundos relativos


def detector_silero(umbral: float = 0.5) -> DetectorVoz:
    from faster_whisper.vad import VadOptions, get_speech_timestamps

    op = VadOptions(threshold=umbral, min_silence_duration_ms=200, speech_pad_ms=100)

    def detectar(audio: np.ndarray) -> list[tuple[float, float]]:
        return [
            (t["start"] / FRECUENCIA_MUESTREO, t["end"] / FRECUENCIA_MUESTREO)
            for t in get_speech_timestamps(audio, op)
        ]

    return detectar


class WhisperPorEnunciados:
    def __init__(
        self,
        transcriptor: Transcriptor,
        detector: DetectorVoz,
        nombre: str = "whisper-vad",
        paso_s: float = 0.5,
        silencio_s: float = 0.6,
        max_s: float = 15.0,
        margen_s: float = 0.2,
    ):
        self.nombre = nombre
        self._t, self._vad = transcriptor, detector
        self._paso, self._sil, self._max, self._margen = paso_s, silencio_s, max_s, margen_s
        self._bufer = np.zeros(0, dtype=np.float32)
        self._inicio_bufer = 0.0
        self._pendiente_s = 0.0
        self._ctx = ""

    def procesar(self, bloque: BloqueAudio) -> list[EventoASR]:
        self._bufer = np.concatenate([self._bufer, bloque.muestras.astype(np.float32)])
        self._pendiente_s += bloque.duracion
        if self._pendiente_s < self._paso:
            return []
        self._pendiente_s = 0.0
        dur = len(self._bufer) / FRECUENCIA_MUESTREO
        tramos = self._vad(self._bufer)
        if not tramos:
            # Solo silencio: se conserva un poco por si la voz empieza justo al final.
            self._descartar_hasta(max(0.0, dur - 1.0))
            return []
        if dur - tramos[-1][1] >= self._sil:
            return self._emitir(tramos[0][0], tramos[-1][1])
        if dur >= self._max:
            # Enunciado demasiado largo: se corta en la pausa más larga entre tramos, o al final.
            huecos = [(tramos[i + 1][0] - tramos[i][1], tramos[i][1]) for i in range(len(tramos) - 1)]
            corte = max(huecos)[1] if huecos else dur
            return self._emitir(tramos[0][0], corte)
        return []

    def finalizar(self) -> list[EventoASR]:
        if len(self._bufer) == 0:
            return []
        tramos = self._vad(self._bufer)
        if not tramos:
            return []
        return self._emitir(tramos[0][0], tramos[-1][1])

    def _emitir(self, ini: float, fin: float) -> list[EventoASR]:
        a = max(0.0, ini - self._margen)
        b = min(len(self._bufer) / FRECUENCIA_MUESTREO, fin + self._margen)
        trozo = self._bufer[int(a * FRECUENCIA_MUESTREO) : int(b * FRECUENCIA_MUESTREO)]
        o = self._inicio_bufer + a
        palabras = [Palabra(p.texto, p.inicio + o, p.fin + o, p.confianza) for p in self._t(trozo, self._ctx)]
        self._descartar_hasta(b)
        if not palabras:
            return []
        self._ctx = (self._ctx + " " + " ".join(p.texto for p in palabras))[-200:]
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

    def _descartar_hasta(self, t_rel: float) -> None:
        n = int(t_rel * FRECUENCIA_MUESTREO)
        self._bufer = self._bufer[n:]
        self._inicio_bufer += n / FRECUENCIA_MUESTREO
