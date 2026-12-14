"""
Prueba de concepto (tarjeta 0.3) · Diarización offline con Resemblyzer.

Qué hace:
  1. Carga un WAV de 16 kHz mono.
  2. Calcula embeddings de voz (d-vectors, modelo GE2E incluido en el paquete
     Resemblyzer) sobre ventanas deslizantes de 1,6 s cada 0,25 s.
  3. Descarta las ventanas sin voz con un detector de energía sencillo.
  4. Agrupa las ventanas en N hablantes (por defecto 2: entrevistador y
     entrevistado) con clustering aglomerativo de Ward sobre embeddings
     normalizados.
  5. Suaviza las etiquetas, construye los turnos de palabra y los guarda en
     formato RTTM (el formato estándar para calcular DER).
  6. Mide el tiempo de proceso y el factor de tiempo real (RTF).

Por qué Resemblyzer en esta prueba: su modelo viene dentro del paquete de PyPI,
así que funciona sin descargar nada de Hugging Face. No es la opción final;
la comparativa de diarización se hace en la tarjeta 1.2.

Uso:
  python poc_diarizacion_resemblyzer.py audio.wav --salida resultados/ --hablantes 2
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from pathlib import Path

import numpy as np
import soundfile as sf
from resemblyzer import VoiceEncoder
from scipy.ndimage import median_filter
from sklearn.cluster import AgglomerativeClustering
from sklearn.preprocessing import normalize

VENTANAS_POR_SEGUNDO = 4  # paso de 0,25 s entre ventanas
DURACION_MINIMA_TURNO = 0.5  # segundos


def cargar_audio(ruta: Path) -> tuple[np.ndarray, int]:
    audio, sr = sf.read(ruta, dtype="float32")
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    if sr != 16000:
        raise ValueError(f"Se esperaba audio a 16 kHz y el fichero está a {sr} Hz")
    # Normalización de volumen (igual que hace Resemblyzer internamente)
    audio = audio / (np.max(np.abs(audio)) + 1e-9) * 0.95
    return audio, sr


def mascara_de_voz(audio: np.ndarray, sr: int, cortes: list[slice], umbral_db: float = -40.0) -> np.ndarray:
    """Marca como voz las ventanas cuya energía supera un umbral relativo al máximo."""
    energias = np.array([10 * np.log10(np.mean(audio[c] ** 2) + 1e-12) for c in cortes])
    return energias > (energias.max() + umbral_db)


def turnos_desde_etiquetas(etiquetas: np.ndarray, voz: np.ndarray, cortes: list[slice], sr: int) -> list[dict]:
    """Convierte etiquetas por ventana en turnos [hablante, inicio, fin]."""
    centros = np.array([(c.start + c.stop) / 2 / sr for c in cortes])
    paso = 1.0 / VENTANAS_POR_SEGUNDO
    turnos: list[dict] = []
    for centro, etiqueta, hay_voz in zip(centros, etiquetas, voz):
        if not hay_voz:
            continue
        inicio, fin = centro - paso / 2, centro + paso / 2
        if turnos and turnos[-1]["hablante"] == int(etiqueta) and inicio - turnos[-1]["fin"] < 0.3:
            turnos[-1]["fin"] = fin
        else:
            turnos.append({"hablante": int(etiqueta), "inicio": inicio, "fin": fin})
    return [t for t in turnos if t["fin"] - t["inicio"] >= DURACION_MINIMA_TURNO]


def guardar_rttm(turnos: list[dict], nombre: str, ruta: Path) -> None:
    lineas = [
        f"SPEAKER {nombre} 1 {t['inicio']:.3f} {t['fin'] - t['inicio']:.3f} <NA> <NA> HABLANTE_{t['hablante']} <NA> <NA>"
        for t in turnos
    ]
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def diarizar(ruta_wav: Path, carpeta_salida: Path, n_hablantes: int) -> dict:
    carpeta_salida.mkdir(parents=True, exist_ok=True)
    audio, sr = cargar_audio(ruta_wav)
    duracion = len(audio) / sr

    t0 = time.perf_counter()
    codificador = VoiceEncoder(device="cpu", verbose=False)
    t_carga_modelo = time.perf_counter() - t0

    t1 = time.perf_counter()
    _, embeddings, cortes = codificador.embed_utterance(audio, return_partials=True, rate=VENTANAS_POR_SEGUNDO)
    voz = mascara_de_voz(audio, sr, cortes)
    # Embeddings normalizados (norma 1) + Ward. En la primera versión se usó
    # enlace medio con distancia coseno y aislaba unas pocas ventanas atípicas
    # como "segundo hablante" (reparto 99,9 % / 0,1 %). Ver experimento 0.3.
    clustering = AgglomerativeClustering(n_clusters=n_hablantes, linkage="ward")
    etiquetas = np.full(len(embeddings), -1)
    etiquetas[voz] = clustering.fit_predict(normalize(embeddings[voz]))
    # Suavizado: elimina cambios de hablante de una sola ventana
    etiquetas_suavizadas = etiquetas.copy()
    etiquetas_suavizadas[voz] = median_filter(etiquetas[voz], size=7, mode="nearest")
    turnos = turnos_desde_etiquetas(etiquetas_suavizadas, voz, cortes, sr)
    t_proceso = time.perf_counter() - t1

    nombre = ruta_wav.stem
    guardar_rttm(turnos, nombre, carpeta_salida / f"{nombre}.rttm")

    tiempo_por_hablante = {}
    for t in turnos:
        clave = f"HABLANTE_{t['hablante']}"
        tiempo_por_hablante[clave] = tiempo_por_hablante.get(clave, 0.0) + t["fin"] - t["inicio"]
    total_voz = sum(tiempo_por_hablante.values())

    resumen = {
        "fichero": ruta_wav.name,
        "duracion_audio_s": round(duracion, 1),
        "ventanas": len(embeddings),
        "ventanas_con_voz": int(voz.sum()),
        "turnos": len(turnos),
        "reparto_de_voz_%": {k: round(100 * v / total_voz, 1) for k, v in sorted(tiempo_por_hablante.items())},
        "tiempo_carga_modelo_s": round(t_carga_modelo, 2),
        "tiempo_proceso_s": round(t_proceso, 1),
        "RTF": round(t_proceso / duracion, 3),
        "equipo": {"plataforma": platform.platform(), "procesador": platform.processor() or platform.machine()},
    }
    (carpeta_salida / f"{nombre}_resumen.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")
    return resumen


def main() -> None:
    parser = argparse.ArgumentParser(description="PoC de diarización offline con Resemblyzer")
    parser.add_argument("audios", nargs="+", type=Path, help="Ficheros WAV de 16 kHz mono")
    parser.add_argument("--salida", type=Path, default=Path("resultados_poc"))
    parser.add_argument("--hablantes", type=int, default=2)
    args = parser.parse_args()
    for ruta in args.audios:
        print(json.dumps(diarizar(ruta, args.salida, args.hablantes), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
