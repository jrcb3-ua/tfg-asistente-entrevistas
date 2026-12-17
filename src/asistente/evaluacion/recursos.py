"""Medición de recursos durante una evaluación: memoria de GPU (nvidia-smi) y RAM del proceso."""

from __future__ import annotations

import resource
import shutil
import subprocess
import threading


def _vram_usada_mb() -> float | None:
    if not shutil.which("nvidia-smi"):
        return None
    try:
        r = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        )
        return float(r.stdout.strip().splitlines()[0])
    except Exception:
        return None


def ram_pico_mb() -> float:
    """Pico de memoria residente del proceso (Linux: ru_maxrss en KiB)."""
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


class MonitorGPU:
    """Muestrea la memoria de GPU usada cada `intervalo_s` y guarda el pico.

    Es memoria de toda la GPU: se resta la línea base medida antes de cargar los modelos
    (`base_mb`), que incluye el escritorio de Windows y otros procesos.
    """

    def __init__(self, intervalo_s: float = 0.5):
        self.base_mb = _vram_usada_mb()
        self.pico_mb = self.base_mb
        self._int = intervalo_s
        self._parar = threading.Event()
        self._hilo = threading.Thread(target=self._bucle, daemon=True)

    def __enter__(self):
        if self.base_mb is not None:
            self._hilo.start()
        return self

    def __exit__(self, *exc):
        self._parar.set()
        if self._hilo.is_alive():
            self._hilo.join(timeout=2)

    def _bucle(self):
        while not self._parar.wait(self._int):
            v = _vram_usada_mb()
            if v is not None and (self.pico_mb is None or v > self.pico_mb):
                self.pico_mb = v

    @property
    def incremento_mb(self) -> float | None:
        if self.base_mb is None or self.pico_mb is None:
            return None
        return self.pico_mb - self.base_mb
