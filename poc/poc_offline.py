"""
Prueba de concepto (tarjeta 0.3) · Transcripción + diarización offline.

Ejecuta, sobre una entrevista grabada:
  - faster-whisper (ASR local) con marcas de tiempo por palabra,
  - pyannote community-1 (diarización local),
  - y une ambos resultados: cada palabra se asigna al hablante cuyo turno
    se solapa más con ella.

Genera en la carpeta de salida:
  <nombre>_transcripcion.txt   texto legible: [mm:ss] HABLANTE: frase
  <nombre>_segmentos.json      segmentos [hablante, t_ini, t_fin, texto, confianza]
  <nombre>.rttm                diarización en formato RTTM (para DER)
  <nombre>_metricas.json       tiempos, RTF y datos del equipo

Requisitos (ver README.md de esta carpeta):
  pip install -r requirements-poc.txt
  Variable de entorno HF_TOKEN con un token de Hugging Face que haya aceptado
  las condiciones de pyannote/speaker-diarization-community-1.

Uso:
  python poc_offline.py RUTA\\audio.wav --modelo small --salida resultados_poc
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import time
from pathlib import Path


def info_equipo() -> dict:
    datos = {"sistema": platform.platform(), "procesador": platform.processor(), "python": platform.python_version(),
             "nucleos_logicos": os.cpu_count(), "docker": os.path.exists("/.dockerenv")}
    if not datos["procesador"] and os.path.exists("/proc/cpuinfo"):  # Linux / contenedor
        for linea in open("/proc/cpuinfo", encoding="utf-8", errors="ignore"):
            if linea.startswith("model name"):
                datos["procesador"] = linea.split(":", 1)[1].strip()
                break
    try:
        import torch

        datos["torch"] = torch.__version__
        datos["cuda_disponible"] = torch.cuda.is_available()
        if torch.cuda.is_available():
            datos["gpu"] = torch.cuda.get_device_name(0)
            datos["vram_gb"] = round(torch.cuda.get_device_properties(0).total_memory / 1024**3, 1)
    except ImportError:
        datos["torch"] = "no instalado"
    try:
        import psutil

        datos["ram_gb"] = round(psutil.virtual_memory().total / 1024**3, 1)
    except ImportError:
        pass
    return datos


def transcribir(ruta: Path, modelo: str, dispositivo: str) -> tuple[list[dict], float, float]:
    from faster_whisper import WhisperModel

    t0 = time.perf_counter()
    tipo = "float16" if dispositivo == "cuda" else "int8"
    whisper = WhisperModel(modelo, device=dispositivo, compute_type=tipo)
    t_carga = time.perf_counter() - t0

    # Se pasa el audio ya cargado (WAV 16 kHz mono) en vez de la ruta: así faster-whisper no usa PyAV,
    # cuya versión 19 eliminó el argumento metadata_errors que faster-whisper 1.2.1 todavía usa.
    import numpy as np
    import soundfile as sf

    audio, sr = sf.read(ruta, dtype="float32", always_2d=True)
    audio = audio.mean(axis=1)
    if sr != 16000:  # el dataset ya está a 16 kHz; esto es solo una salvaguarda
        audio = np.interp(np.arange(0, len(audio), sr / 16000), np.arange(len(audio)), audio).astype(np.float32)

    t1 = time.perf_counter()
    segmentos, _ = whisper.transcribe(audio, language="es", word_timestamps=True, vad_filter=True)
    palabras = []
    for seg in segmentos:  # el generador se consume aquí: aquí ocurre el cómputo
        for p in seg.words or []:
            palabras.append({"inicio": p.start, "fin": p.end, "texto": p.word, "prob": p.probability})
    return palabras, t_carga, time.perf_counter() - t1


def diarizar(ruta: Path, dispositivo: str) -> tuple[list[dict], float, float]:
    import soundfile as sf
    import torch
    from pyannote.audio import Pipeline

    token = os.environ.get("HF_TOKEN")
    if not token:
        raise SystemExit("Falta la variable de entorno HF_TOKEN (ver README.md).")

    t0 = time.perf_counter()
    pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization-community-1", token=token)
    pipeline.to(torch.device(dispositivo))
    t_carga = time.perf_counter() - t0

    # Se pasa el audio ya cargado para no depender de ffmpeg/torchcodec en Windows.
    audio, sr = sf.read(ruta, dtype="float32", always_2d=True)
    entrada = {"waveform": torch.from_numpy(audio.T), "sample_rate": sr}

    t1 = time.perf_counter()
    salida = pipeline(entrada, num_speakers=2)
    # "exclusive": sin solapes, más fácil de alinear con el texto de Whisper.
    diarizacion = getattr(salida, "exclusive_speaker_diarization", salida)
    turnos = []
    for turno, _, hablante in diarizacion.itertracks(yield_label=True):
        turnos.append({"hablante": hablante, "inicio": turno.start, "fin": turno.end})
    return turnos, t_carga, time.perf_counter() - t1


def asignar_hablantes(palabras: list[dict], turnos: list[dict]) -> list[dict]:
    """Une palabras consecutivas del mismo hablante en segmentos."""

    def hablante_de(p: dict) -> str:
        mejor, solape_max = "DESCONOCIDO", 0.0
        for t in turnos:
            solape = min(p["fin"], t["fin"]) - max(p["inicio"], t["inicio"])
            if solape > solape_max:
                mejor, solape_max = t["hablante"], solape
        return mejor

    segmentos: list[dict] = []
    for p in palabras:
        h = hablante_de(p)
        if segmentos and segmentos[-1]["hablante"] == h:
            s = segmentos[-1]
            s["fin"], s["texto"] = p["fin"], s["texto"] + p["texto"]
            s["_probs"].append(p["prob"])
        else:
            segmentos.append({"hablante": h, "inicio": p["inicio"], "fin": p["fin"], "texto": p["texto"], "_probs": [p["prob"]]})
    for s in segmentos:
        s["confianza"] = round(sum(s["_probs"]) / len(s["_probs"]), 3)
        s["texto"] = s["texto"].strip()
        del s["_probs"]
    return segmentos


def main() -> None:
    parser = argparse.ArgumentParser(description="PoC offline: faster-whisper + pyannote community-1")
    parser.add_argument("audio", type=Path)
    parser.add_argument("--modelo", default="small", help="tiny, base, small, medium, large-v3, turbo…")
    parser.add_argument("--dispositivo", default=None, help="cuda o cpu (por defecto, cuda si está disponible)")
    parser.add_argument("--salida", type=Path, default=Path("resultados_poc"))
    args = parser.parse_args()

    import soundfile as sf
    import torch

    dispositivo = args.dispositivo or ("cuda" if torch.cuda.is_available() else "cpu")
    args.salida.mkdir(parents=True, exist_ok=True)
    nombre = args.audio.stem
    duracion = sf.info(args.audio).duration

    print(f"Audio: {args.audio.name} ({duracion / 60:.1f} min) · dispositivo: {dispositivo} · modelo: {args.modelo}")
    palabras, carga_asr, t_asr = transcribir(args.audio, args.modelo, dispositivo)
    print(f"ASR terminado en {t_asr:.1f} s")
    turnos, carga_diar, t_diar = diarizar(args.audio, dispositivo)
    print(f"Diarización terminada en {t_diar:.1f} s")
    segmentos = asignar_hablantes(palabras, turnos)

    with open(args.salida / f"{nombre}_transcripcion.txt", "w", encoding="utf-8") as f:
        for s in segmentos:
            m, sg = divmod(int(s["inicio"]), 60)
            f.write(f"[{m:02d}:{sg:02d}] {s['hablante']}: {s['texto']}\n")
    (args.salida / f"{nombre}_segmentos.json").write_text(json.dumps(segmentos, indent=2, ensure_ascii=False), encoding="utf-8")
    with open(args.salida / f"{nombre}.rttm", "w", encoding="utf-8") as f:
        for t in turnos:
            f.write(f"SPEAKER {nombre} 1 {t['inicio']:.3f} {t['fin'] - t['inicio']:.3f} <NA> <NA> {t['hablante']} <NA> <NA>\n")

    metricas = {
        "audio": args.audio.name,
        "duracion_s": round(duracion, 1),
        "modelo_whisper": args.modelo,
        "dispositivo": dispositivo,
        "carga_modelos_s": {"whisper": round(carga_asr, 1), "pyannote": round(carga_diar, 1)},
        "tiempo_s": {"asr": round(t_asr, 1), "diarizacion": round(t_diar, 1)},
        "RTF": {"asr": round(t_asr / duracion, 3), "diarizacion": round(t_diar / duracion, 3),
                "total": round((t_asr + t_diar) / duracion, 3)},
        "palabras": len(palabras),
        "segmentos": len(segmentos),
        "equipo": info_equipo(),
    }
    (args.salida / f"{nombre}_metricas.json").write_text(json.dumps(metricas, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(metricas, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
