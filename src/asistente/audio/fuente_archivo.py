"""Fuente de audio desde un fichero WAV, reproducido como si fuera el micrófono (RF-10).

- Siempre produce los mismos bloques (contenido y tiempos) para el mismo fichero y
  configuración: la evaluación es repetible (criterio de aceptación de la tarjeta 1.3).
- En modo `tiempo_real=True` entrega cada bloque cuando "ha sonado" según un reloj
  monótono sin deriva acumulada; así la latencia medida equivale a la del uso en directo.
- En modo acelerado (`tiempo_real=False`) entrega los bloques sin esperar: sirve para medir
  WER/DER rápido, pero entonces la latencia no es representativa.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import AsyncIterator
from pathlib import Path

import numpy as np
import soundfile as sf

from ..nucleo.modelos import FRECUENCIA_MUESTREO, BloqueAudio


def leer_wav(ruta: str | Path, inicio_s: float = 0.0, duracion_s: float | None = None) -> np.ndarray:
    """Lee un WAV de 16 kHz como float32 mono, opcionalmente un tramo."""
    info = sf.info(str(ruta))
    if info.samplerate != FRECUENCIA_MUESTREO:
        raise ValueError(
            f"{ruta}: {info.samplerate} Hz; el sistema trabaja a 16 kHz. Convierte con: "
            "ffmpeg -i ENTRADA -ac 1 -ar 16000 -c:a pcm_s16le SALIDA.wav"
        )
    ini = int(inicio_s * FRECUENCIA_MUESTREO)
    fin = None if duracion_s is None else ini + int(duracion_s * FRECUENCIA_MUESTREO)
    audio, _ = sf.read(str(ruta), dtype="float32", always_2d=True, start=ini, stop=fin)
    return audio.mean(axis=1).astype(np.float32)


class FuenteArchivo:
    def __init__(
        self,
        ruta: str | Path,
        tam_bloque_s: float = 0.1,
        tiempo_real: bool = True,
        velocidad: float = 1.0,
        inicio_s: float = 0.0,
        duracion_s: float | None = None,
    ):
        if velocidad <= 0:
            raise ValueError("velocidad debe ser > 0")
        self.ruta = Path(ruta)
        self._audio = leer_wav(ruta, inicio_s, duracion_s)
        self._muestras_bloque = max(1, int(round(tam_bloque_s * FRECUENCIA_MUESTREO)))
        self._tiempo_real = tiempo_real
        self._velocidad = velocidad
        self._cerrada = False
        self.t_inicio_reloj: float | None = None
        """Instante de reloj (perf_counter) en que «empezó a sonar» el audio; base para medir latencias."""

    @property
    def duracion(self) -> float:
        return len(self._audio) / FRECUENCIA_MUESTREO

    def reloj_de_audio(self, t_audio: float) -> float:
        """Instante de reloj en que termina de sonar el audio hasta `t_audio` (modo tiempo real)."""
        assert self.t_inicio_reloj is not None, "la fuente aún no ha empezado"
        return self.t_inicio_reloj + t_audio / self._velocidad

    async def bloques(self) -> AsyncIterator[BloqueAudio]:
        n = self._muestras_bloque
        self.t_inicio_reloj = time.perf_counter()
        for i in range(0, len(self._audio), n):
            if self._cerrada:
                break
            bloque = BloqueAudio(self._audio[i : i + n], inicio=i / FRECUENCIA_MUESTREO)
            if self._tiempo_real:
                espera = self.reloj_de_audio(bloque.fin) - time.perf_counter()
                if espera > 0:
                    await asyncio.sleep(espera)
            else:
                await asyncio.sleep(0)  # cede el control para no acaparar el bucle
            yield bloque

    async def cerrar(self) -> None:
        self._cerrada = True
