"""Descarga de modelos que no vienen de Hugging Face (tarjeta 1.1): modelos de Vosk en castellano.

Los modelos de Whisper y pyannote los descarga cada librería en `HF_HOME` (/modelos) la primera
vez. Los de Vosk se publican como zip en alphacephei.com (licencia Apache 2.0).
"""

from __future__ import annotations

import shutil
import urllib.request
import zipfile
from pathlib import Path

VOSK = {
    "vosk-model-small-es-0.42": "https://alphacephei.com/vosk/models/vosk-model-small-es-0.42.zip",
    "vosk-model-es-0.42": "https://alphacephei.com/vosk/models/vosk-model-es-0.42.zip",
}


def descargar_vosk(destino: Path, nombres: list[str] | None = None) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    for nombre in nombres or list(VOSK):
        carpeta = destino / nombre
        if carpeta.exists():
            print(f"· {nombre}: ya descargado")
            continue
        zip_ = destino / f"{nombre}.zip"
        print(f"→ Descargando {nombre} ...", flush=True)
        with urllib.request.urlopen(VOSK[nombre], timeout=60) as r, open(zip_, "wb") as f:
            shutil.copyfileobj(r, f, length=1 << 20)
        with zipfile.ZipFile(zip_) as z:
            z.extractall(destino)
        zip_.unlink()
        print(f"   {nombre} listo en {carpeta}", flush=True)
