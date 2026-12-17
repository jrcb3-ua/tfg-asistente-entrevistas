"""Datos sintéticos compartidos: un WAV de 12 s y su referencia (palabras y turnos)."""

from __future__ import annotations

import numpy as np
import pytest
import soundfile as sf

from asistente.nucleo.modelos import FRECUENCIA_MUESTREO, Palabra, TurnoHablante

# Dos hablantes alternando; cada palabra dura 0,4 s con 0,1 s de pausa.
FRASES = [
    ("A", 0.0, "buenos días gracias por venir"),
    ("B", 3.0, "gracias a vosotros por invitarme"),
    ("A", 6.0, "háblenos de su experiencia en 2019"),
    ("B", 9.0, "trabajé en una empresa de software"),
]


def _palabras_y_turnos():
    palabras, turnos = [], []
    for hablante, t0, frase in FRASES:
        t = t0
        for w in frase.split():
            palabras.append(Palabra(w, round(t, 3), round(t + 0.4, 3)))
            t += 0.5
        turnos.append(TurnoHablante(hablante, t0, round(t - 0.1, 3)))
    return palabras, turnos


@pytest.fixture
def referencia():
    return _palabras_y_turnos()


@pytest.fixture
def wav_sintetico(tmp_path):
    rng = np.random.default_rng(1)
    audio = (0.05 * rng.standard_normal(12 * FRECUENCIA_MUESTREO)).astype(np.float32)
    ruta = tmp_path / "sintetico.wav"
    sf.write(ruta, audio, FRECUENCIA_MUESTREO, subtype="PCM_16")
    return ruta
