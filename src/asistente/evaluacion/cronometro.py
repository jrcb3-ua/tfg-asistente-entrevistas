"""Latencia con reloj simulado que tiene en cuenta el cómputo (tarjetas 1.1 y 1.2).

Para no tener que reproducir cada fragmento a velocidad real, el banco puede alimentar los
motores tan rápido como pueda y reconstruir cuándo habría salido cada resultado en directo:

    disponible(i) = fin de audio del bloque i          (el bloque «ha sonado»)
    inicio(i)     = max(disponible(i), fin(i - 1))     (el motor estaba libre o aún ocupado)
    fin(i)        = inicio(i) + tiempo de cómputo real del bloque i

Un resultado emitido al procesar el bloque i sale en fin(i), y su latencia es fin(i) menos el
instante de audio en que termina lo que describe. Es el mismo enfoque «consciente del cómputo»
que usan Macháček et al. (2023) para evaluar Whisper-Streaming. Supone un único motor
ejecutándose de forma secuencial, que es como lo ejecuta el orquestador (un hilo por motor).
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from ..nucleo.modelos import BloqueAudio, EventoASR, TurnoHablante


@dataclass
class _Reloj:
    fin_anterior: float = 0.0
    computo_total: float = 0.0
    salidas: list = field(default_factory=list)  # (t_salida_simulado, objeto)

    def medir(self, disponible: float, fn, *args):
        t0 = time.perf_counter()
        r = fn(*args)
        dt = time.perf_counter() - t0
        self.computo_total += dt
        inicio = max(disponible, self.fin_anterior)
        self.fin_anterior = inicio + dt
        for x in r:
            self.salidas.append((self.fin_anterior, x))
        return r


class ASRCronometrado:
    """Envuelve un `MotorASR` y anota el instante simulado de salida de cada evento."""

    def __init__(self, motor, duracion: float):
        self._m, self._dur, self.reloj = motor, duracion, _Reloj()
        self.nombre = getattr(motor, "nombre", "asr")

    def procesar(self, bloque: BloqueAudio) -> list[EventoASR]:
        return self.reloj.medir(bloque.fin, self._m.procesar, bloque)

    def finalizar(self) -> list[EventoASR]:
        return self.reloj.medir(self._dur, self._m.finalizar)

    def latencias(self, confirmado: bool) -> list[float]:
        """Latencia por palabra (como en tiempo real); si el evento no trae palabras, por evento."""
        return [
            t - min(fin, self._dur)
            for t, e in self.reloj.salidas
            if e.confirmado == confirmado
            for fin in ([p.fin for p in e.palabras] if e.palabras else [e.fin])
        ]


class DiarizadorCronometrado:
    def __init__(self, diarizador, duracion: float):
        self._d, self._dur, self.reloj = diarizador, duracion, _Reloj()
        self.nombre = getattr(diarizador, "nombre", "diarizador")

    def __getattr__(self, nombre):  # registrar_huella y otros atributos del diarizador envuelto
        return getattr(self._d, nombre)

    def procesar(self, bloque: BloqueAudio) -> list[TurnoHablante]:
        return self.reloj.medir(bloque.fin, self._d.procesar, bloque)

    def finalizar(self) -> list[TurnoHablante]:
        return self.reloj.medir(self._dur, self._d.finalizar)

    def latencias(self) -> list[float]:
        return [t - min(x.fin, self._dur) for t, x in self.reloj.salidas]
