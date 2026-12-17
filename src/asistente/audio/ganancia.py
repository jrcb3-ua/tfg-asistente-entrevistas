"""Control automático de ganancia causal (experimento de la tarjeta 1.1 para voces de bajo nivel).

Motivo: en E07 el entrevistador llega por videollamada ≈ 6 dB más bajo que el candidato y en
E08 todo el audio está a −39,6 dB. Se prueba si igualar el nivel antes del ASR y la
diarización mejora WER/DER. Es causal (solo usa audio pasado), así que vale en directo.

Algoritmo: se estima el nivel RMS de la voz con una media exponencial que solo se actualiza
en bloques con energía por encima de un umbral de ruido, y se aplica la ganancia que lleva ese
nivel a `objetivo_dbfs`, limitada a `max_ganancia_db` y con un limitador de picos.
"""

from __future__ import annotations

import numpy as np

from ..nucleo.modelos import BloqueAudio


class GananciaAutomatica:
    def __init__(
        self,
        objetivo_dbfs: float = -23.0,
        max_ganancia_db: float = 18.0,
        umbral_ruido_dbfs: float = -55.0,
        constante_s: float = 2.0,
    ):
        self._obj, self._max, self._umbral, self._tau = (
            objetivo_dbfs,
            max_ganancia_db,
            umbral_ruido_dbfs,
            constante_s,
        )
        self._nivel_db: float | None = None

    def __call__(self, bloque: BloqueAudio) -> BloqueAudio:
        x = bloque.muestras.astype(np.float32)
        rms = float(np.sqrt(np.mean(x * x))) if len(x) else 0.0
        db = 20 * np.log10(rms + 1e-12)
        if db > self._umbral:
            a = min(1.0, bloque.duracion / self._tau)
            self._nivel_db = db if self._nivel_db is None else (1 - a) * self._nivel_db + a * db
        if self._nivel_db is None:
            return bloque
        g_db = float(np.clip(self._obj - self._nivel_db, -self._max, self._max))
        y = np.tanh(x * 10 ** (g_db / 20))  # limitador suave: evita recortes duros
        return BloqueAudio(y.astype(np.float32), bloque.inicio)


class ConGanancia:
    """Envuelve un motor (ASR o diarizador) y le pasa el audio con ganancia automática."""

    def __init__(self, motor, agc: GananciaAutomatica):
        self._m, self._agc = motor, agc
        self.nombre = getattr(motor, "nombre", "motor") + "+agc"

    def __getattr__(self, n):
        return getattr(self._m, n)

    def procesar(self, bloque):
        return self._m.procesar(self._agc(bloque))

    def finalizar(self):
        return self._m.finalizar()
