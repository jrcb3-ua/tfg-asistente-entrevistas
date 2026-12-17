"""Whisper en streaming con la política LocalAgreement-n (Macháček, Dabre y Bojar, 2023).

Whisper no es un modelo de streaming: transcribe ventanas completas. La política convierte
esas transcripciones repetidas en una salida incremental estable:

1. Se acumula audio en un búfer y, cada `paso_s` segundos de audio nuevo, se transcribe el
   búfer entero (con el texto confirmado que ya salió del búfer como contexto).
2. Una palabra se **confirma** cuando las `n` últimas hipótesis coinciden en ella (prefijo común
   de la parte aún no confirmada). Lo demás se emite como texto **parcial**.
3. Cuando el búfer supera `max_bufer_s`, se recorta por el final de la última palabra
   confirmada, para que el coste por paso no crezca sin límite.

Implementación propia y simplificada a partir del artículo y del repositorio de referencia
(`ufal/whisper_streaming`, MIT); no se copia código.
"""

from __future__ import annotations

import re
from collections.abc import Callable

import numpy as np

from ..nucleo.modelos import FRECUENCIA_MUESTREO, BloqueAudio, EventoASR, Palabra

Transcriptor = Callable[[np.ndarray, str], list[Palabra]]


def _clave(p: Palabra) -> str:
    return re.sub(r"[^\w]", "", p.texto.lower())


class WhisperLocalAgreement:
    def __init__(
        self,
        transcriptor: Transcriptor,
        nombre: str = "whisper-la",
        n: int = 2,
        paso_s: float = 1.0,
        max_bufer_s: float = 15.0,
        contexto_caracteres: int = 200,
    ):
        if n < 2:
            raise ValueError("LocalAgreement necesita n >= 2")
        self.nombre = nombre
        self._t = transcriptor
        self._n, self._paso, self._max = n, paso_s, max_bufer_s
        self._ctx_max = contexto_caracteres
        self._bufer = np.zeros(0, dtype=np.float32)
        self._inicio_bufer = 0.0  # instante de audio de la primera muestra del búfer
        self._pendiente_s = 0.0
        self._hipotesis: list[list[Palabra]] = []  # últimas n-1 hipótesis (solo la parte no confirmada)
        self._confirmadas: list[Palabra] = []
        self._fin_confirmado = 0.0

    # --- Puerto MotorASR ---
    def procesar(self, bloque: BloqueAudio) -> list[EventoASR]:
        self._bufer = np.concatenate([self._bufer, bloque.muestras.astype(np.float32)])
        self._pendiente_s += bloque.duracion
        if self._pendiente_s < self._paso:
            return []
        self._pendiente_s = 0.0
        return self._iterar()

    def finalizar(self) -> list[EventoASR]:
        if len(self._bufer) == 0:
            return []
        nuevas = self._no_confirmadas(self._transcribir())
        self._bufer = np.zeros(0, dtype=np.float32)
        return [self._confirmar(nuevas)] if nuevas else []

    # --- Lógica ---
    def _transcribir(self) -> list[Palabra]:
        # Contexto = solo lo confirmado que ya salió del búfer. Si se le pasara también lo
        # confirmado que sigue dentro del audio, Whisper tiende a no volver a transcribirlo y a
        # saltarse palabras (error detectado en la comparativa del 17/12: tramos de 4-7 palabras
        # borradas; el repositorio de referencia hace lo mismo que aquí).
        previo = [p for p in self._confirmadas if p.fin <= self._inicio_bufer + 0.01]
        ctx = " ".join(p.texto for p in previo)[-self._ctx_max :]
        rel = self._t(self._bufer, ctx)
        o = self._inicio_bufer
        return [Palabra(p.texto, p.inicio + o, p.fin + o, p.confianza) for p in rel]

    def _no_confirmadas(self, hip: list[Palabra]) -> list[Palabra]:
        """Parte de la hipótesis posterior a lo confirmado (con tolerancia y sin repetir el final)."""
        nuevas = [p for p in hip if p.inicio > self._fin_confirmado - 0.1]
        # Whisper a veces repite al principio las últimas palabras ya confirmadas: se quitan
        # si coinciden como n-grama (1-5 palabras) con la cola de lo confirmado.
        if nuevas and self._confirmadas and abs(nuevas[0].inicio - self._fin_confirmado) < 1.0:
            for k in range(min(5, len(nuevas), len(self._confirmadas)), 0, -1):
                cola = [_clave(p) for p in self._confirmadas[-k:]]
                if [_clave(p) for p in nuevas[:k]] == cola:
                    nuevas = nuevas[k:]
                    break
        return nuevas

    def _iterar(self) -> list[EventoASR]:
        actual = self._no_confirmadas(self._transcribir())
        anteriores = [self._no_confirmadas(h) for h in self._hipotesis]
        acordadas: list[Palabra] = []
        if len(anteriores) == self._n - 1:
            for i, p in enumerate(actual):
                if all(i < len(h) and _clave(h[i]) == _clave(p) for h in anteriores):
                    acordadas.append(p)
                else:
                    break
        eventos = []
        if acordadas:
            eventos.append(self._confirmar(acordadas))
            actual = actual[len(acordadas) :]
        self._hipotesis = (self._hipotesis + [actual])[-(self._n - 1) :]
        if actual:
            eventos.append(
                EventoASR(
                    " ".join(p.texto for p in actual), actual[0].inicio, actual[-1].fin, False, tuple(actual)
                )
            )
        self._recortar()
        return eventos

    def _confirmar(self, palabras: list[Palabra]) -> EventoASR:
        self._confirmadas += palabras
        self._fin_confirmado = palabras[-1].fin
        conf = sum(p.confianza for p in palabras) / len(palabras)
        return EventoASR(
            " ".join(p.texto for p in palabras),
            palabras[0].inicio,
            palabras[-1].fin,
            True,
            tuple(palabras),
            conf,
        )

    def _recortar(self) -> None:
        duracion = len(self._bufer) / FRECUENCIA_MUESTREO
        if duracion <= self._max:
            return
        corte = self._fin_confirmado
        if corte <= self._inicio_bufer:
            # Nada confirmado en el búfer (p. ej. silencio o ruido largo): se descarta lo más
            # antiguo para no superar el límite; se pierde como mucho audio no reconocido.
            corte = self._inicio_bufer + duracion - self._max / 2
        n = int((corte - self._inicio_bufer) * FRECUENCIA_MUESTREO)
        self._bufer = self._bufer[n:]
        self._inicio_bufer += n / FRECUENCIA_MUESTREO
        self._hipotesis = [[p for p in h if p.inicio >= self._inicio_bufer] for h in self._hipotesis]
