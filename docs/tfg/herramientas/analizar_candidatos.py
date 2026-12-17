"""Analiza audios candidatos al dataset (sustituto de E09, 17/12/2026).

Para cada WAV (16 kHz mono) diariza con pyannote community-1 permitiendo hasta 6 hablantes e
informa de lo que decide si un vídeo sirve como fragmento: cuántas voces hay y cuánto habla
cada una, cuándo aparece y desaparece cada voz (una voz que solo existe en una parte del vídeo
delata que hay varias entrevistas seguidas) y el reparto por tramos de 3 minutos.

Uso (en el contenedor; lo lanza dataset/herramientas/SUSTITUIR_E09.bat): python analizar_candidatos.py /datos/candidatos/*.wav
"""

from __future__ import annotations

import os
import sys
from collections import defaultdict

import numpy as np
import soundfile as sf
import torch
from pyannote.audio import Pipeline


def main(rutas: list[str]) -> None:
    disp = "cuda" if torch.cuda.is_available() else "cpu"
    pipe = Pipeline.from_pretrained("pyannote/speaker-diarization-community-1", token=os.environ["HF_TOKEN"])
    pipe.to(torch.device(disp))
    for ruta in rutas:
        x, sr = sf.read(ruta, dtype="float32")
        dur = len(x) / sr
        rms = 20 * np.log10(np.sqrt(np.mean(x**2)) + 1e-12)
        salida = pipe({"waveform": torch.from_numpy(x).unsqueeze(0), "sample_rate": sr}, min_speakers=1, max_speakers=6)
        diar = getattr(salida, "exclusive_speaker_diarization", salida)
        turnos = [(h, s.start, s.end) for s, _, h in diar.itertracks(yield_label=True)]
        tiempo, n, primero, ultimo = defaultdict(float), defaultdict(int), {}, {}
        for h, a, b in turnos:
            tiempo[h] += b - a
            n[h] += 1
            primero.setdefault(h, a)
            ultimo[h] = b
        voz = sum(tiempo.values())
        print(f"\n=== {os.path.basename(ruta)} · {dur / 60:.1f} min · nivel medio {rms:.1f} dBFS · voz {voz / dur:.0%}")
        for h in sorted(tiempo, key=tiempo.get, reverse=True):
            print(
                f"  {h}: {tiempo[h] / 60:5.1f} min ({tiempo[h] / voz:4.0%}) · {n[h]:3d} turnos · "
                f"presente de {primero[h] / 60:5.1f} a {ultimo[h] / 60:5.1f} min"
            )
        print("  Reparto por tramos de 3 min (hablante: %):")
        for t0 in range(0, int(dur), 180):
            reparto = defaultdict(float)
            for h, a, b in turnos:
                reparto[h] += max(0.0, min(b, t0 + 180) - max(a, t0))
            total = sum(reparto.values()) or 1
            print(
                f"   {t0 // 60:3d}-{min(dur, t0 + 180) / 60:4.1f} min: "
                + ", ".join(f"{h[-2:]} {v / total:.0%}" for h, v in sorted(reparto.items()) if v > 1)
            )


if __name__ == "__main__":
    main(sys.argv[1:])
