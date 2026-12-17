"""Fuente de audio desde un micrófono local con `sounddevice` (RF-09, ejecución nativa).

En Windows con Docker (ADR-001) el contenedor no accede al micrófono: allí la captura la
hace el navegador y llega por WebSocket (`FuenteNavegador`, tarjeta 2.1). Esta fuente sirve
cuando el backend se ejecuta de forma nativa (Linux/macOS) y para listar dispositivos.
`sounddevice` es una dependencia opcional: solo se importa al usarla.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator

import numpy as np

from ..nucleo.modelos import FRECUENCIA_MUESTREO, BloqueAudio


def listar_microfonos() -> list[dict]:
    import sounddevice as sd  # noqa: PLC0415 - dependencia opcional

    return [
        {"indice": i, "nombre": d["name"], "canales": d["max_input_channels"]}
        for i, d in enumerate(sd.query_devices())
        if d["max_input_channels"] > 0
    ]


class FuenteMicrofono:
    def __init__(self, dispositivo: int | str | None = None, tam_bloque_s: float = 0.1):
        self._dispositivo = dispositivo
        self._n = int(tam_bloque_s * FRECUENCIA_MUESTREO)
        self._cola: asyncio.Queue[np.ndarray | None] = asyncio.Queue()
        self._flujo = None

    async def bloques(self) -> AsyncIterator[BloqueAudio]:
        import sounddevice as sd  # noqa: PLC0415

        bucle = asyncio.get_running_loop()

        def callback(indata, frames, tiempo, estado):  # noqa: ARG001 - firma de sounddevice
            bucle.call_soon_threadsafe(self._cola.put_nowait, indata[:, 0].copy())

        self._flujo = sd.InputStream(
            samplerate=FRECUENCIA_MUESTREO,
            channels=1,
            dtype="float32",
            blocksize=self._n,
            device=self._dispositivo,
            callback=callback,
        )
        self._flujo.start()
        t = 0.0
        while (muestras := await self._cola.get()) is not None:
            bloque = BloqueAudio(muestras, inicio=t)
            t = bloque.fin
            yield bloque

    async def cerrar(self) -> None:
        if self._flujo is not None:
            self._flujo.stop()
            self._flujo.close()
        await self._cola.put(None)
