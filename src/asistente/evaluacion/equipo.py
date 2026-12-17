"""Descripción del hardware y software en que se ejecuta una evaluación (para informes reproducibles)."""

from __future__ import annotations

import os
import platform
from importlib import metadata

PAQUETES = (
    "asistente-entrevistas",
    "numpy",
    "jiwer",
    "pyannote.metrics",
    "torch",
    "faster-whisper",
    "ctranslate2",
    "pyannote.audio",
)


def _procesador() -> str:
    if os.path.exists("/proc/cpuinfo"):
        with open("/proc/cpuinfo", encoding="utf-8", errors="ignore") as f:
            for linea in f:
                if linea.startswith("model name"):
                    return linea.split(":", 1)[1].strip()
    return platform.processor() or platform.machine()


def _ram_gb() -> float | None:
    if os.path.exists("/proc/meminfo"):
        with open("/proc/meminfo", encoding="utf-8") as f:
            for linea in f:
                if linea.startswith("MemTotal"):
                    return round(int(linea.split()[1]) / 1024**2, 1)
    return None


def describir() -> dict:
    datos = {
        "sistema": platform.platform(),
        "python": platform.python_version(),
        "procesador": _procesador(),
        "nucleos_logicos": os.cpu_count(),
        "ram_gb": _ram_gb(),
        "docker": os.path.exists("/.dockerenv"),
        "paquetes": {},
    }
    for p in PAQUETES:
        try:
            datos["paquetes"][p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            pass
    try:
        import torch  # noqa: PLC0415 - opcional

        if torch.cuda.is_available():
            datos["gpu"] = torch.cuda.get_device_name(0)
            datos["vram_gb"] = round(torch.cuda.get_device_properties(0).total_memory / 1024**3, 1)
    except ImportError:
        pass
    return datos
