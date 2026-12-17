"""Pre-anotación del dataset (tarjeta 1.7): borradores de referencia para corregir a mano.

Se usa el mejor modelo offline disponible, distinto del que usará el sistema en directo,
para no sesgar la referencia hacia el sistema evaluado (normas en `dataset/NORMAS_ANOTACION.md`):

- ASR: faster-whisper `large-v3` (offline, búsqueda en haz de 5, con marcas por palabra).
- Diarización: pyannote `speaker-diarization-community-1`, salida exclusiva (sin solapes).

Mejora respecto a la PoC 0.3 (que asignaba palabra a palabra y fragmentaba los cambios de
turno): se suavizan los cambios de hablante de 1-2 palabras y se agrupan las palabras en líneas
por hablante, cortando en pausas largas o en líneas demasiado largas.

Salida en `<datos>/referencias/`:
- `EXX_borrador.txt`     borrador sin tocar (para comparar después cuánto se corrigió).
- `EXX_referencia.txt`   copia para corregir; empieza con «# ESTADO: SIN REVISAR».
- `EXX_dudas.txt`        palabras con baja confianza del modelo, con su minuto, para revisarlas primero.
- `EXX_preanotacion.json` modelos, versiones, tiempos y palabras con hablante y probabilidad.
"""

from __future__ import annotations

import json
import os
import time
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

from .._compat import solape
from . import referencias as R

UMBRAL_DUDA = 0.5
MARCA_SIN_REVISAR = "ESTADO: SIN REVISAR"


@dataclass
class PalabraH:
    texto: str
    inicio: float
    fin: float
    prob: float
    hablante: str = ""


# ---------------------------------------------------------------- lógica pura (testeada sin modelos)


def asignar_hablantes(palabras: list[PalabraH], turnos: list[tuple[str, float, float]]) -> list[PalabraH]:
    """Cada palabra recibe el hablante con más solape; si no solapa con nadie, el del turno más cercano."""
    for p in palabras:
        mejor, mejor_s = None, 0.0
        for h, a, b in turnos:
            s = solape(p.inicio, p.fin, a, b)
            if s > mejor_s:
                mejor, mejor_s = h, s
        if mejor is None and turnos:
            centro = (p.inicio + p.fin) / 2
            mejor = min(turnos, key=lambda t: min(abs(centro - t[1]), abs(centro - t[2])))[0]
        p.hablante = mejor or "SPEAKER_00"
    return palabras


def suavizar(palabras: list[PalabraH], max_palabras: int = 2, max_seg: float = 0.8) -> list[PalabraH]:
    """Reasigna «islas» cortas de otro hablante encajadas entre dos tramos del mismo hablante."""
    if len(palabras) < 3:
        return palabras
    tramos: list[list[int]] = []
    for i, p in enumerate(palabras):
        if tramos and palabras[tramos[-1][0]].hablante == p.hablante:
            tramos[-1].append(i)
        else:
            tramos.append([i])
    for k in range(1, len(tramos) - 1):
        isla = tramos[k]
        antes, despues = palabras[tramos[k - 1][0]].hablante, palabras[tramos[k + 1][0]].hablante
        dur = palabras[isla[-1]].fin - palabras[isla[0]].inicio
        if antes == despues and len(isla) <= max_palabras and dur <= max_seg:
            for i in isla:
                palabras[i].hablante = antes
    return palabras


def agrupar_lineas(
    palabras: list[PalabraH], pausa_max: float = 2.0, dur_objetivo: float = 25.0, dur_max: float = 45.0
) -> list[tuple[str, float, float, str]]:
    """Agrupa palabras consecutivas del mismo hablante en líneas (hablante, inicio, fin, texto)."""
    lineas: list[tuple[str, float, float, str]] = []
    actual: list[PalabraH] = []

    def cerrar():
        if actual:
            texto = "".join(p.texto for p in actual).strip()
            lineas.append((actual[0].hablante, actual[0].inicio, actual[-1].fin, texto))
            actual.clear()

    for p in palabras:
        if actual:
            dur = p.fin - actual[0].inicio
            fin_frase = actual[-1].texto.rstrip().endswith((".", "?", "!"))
            if (
                p.hablante != actual[-1].hablante
                or p.inicio - actual[-1].fin > pausa_max
                or (dur > dur_objetivo and fin_frase)
                or dur > dur_max
            ):
                cerrar()
        actual.append(p)
    cerrar()
    return lineas


def asignar_roles(lineas: list[tuple[str, float, float, str]]) -> dict[str, str]:
    """De los dos hablantes con más tiempo, ENTREVISTADOR es el que habla menos; los demás, OTRO.

    Regla elegida midiendo sobre los 10 borradores del dataset (2026-12-14): «habla menos» acierta
    8 de 10; «formula más preguntas» solo 6 (falla en podcasts, donde el invitado hace muchas
    preguntas retóricas). Ninguna regla textual acierta siempre: el borrador se revisa a mano y en
    directo el rol se fija con la huella de voz del entrevistador (RF-04, tarjeta 1.2).
    """
    tiempo: Counter = Counter()
    for h, a, b, _ in lineas:
        tiempo[h] += b - a
    principales = [h for h, _ in tiempo.most_common(2)]
    roles = {h: "OTRO" for h in tiempo}
    if len(principales) == 1:
        roles[principales[0]] = "ENTREVISTADO"
    elif principales:
        mas, menos = principales
        roles[menos], roles[mas] = "ENTREVISTADOR", "ENTREVISTADO"
    return roles


def a_turnos(lineas, roles) -> list[R.Turno]:
    return [R.Turno(round(a, 1), round(max(b, a + 0.1), 1), roles[h], t) for h, a, b, t in lineas]


# ---------------------------------------------------------------- modelos (se ejecuta en Docker con GPU)

_MODELOS: dict = {}  # se cargan una vez y se reutilizan para todos los fragmentos


def _transcribir(audio, modelo: str, dispositivo: str) -> tuple[list[PalabraH], dict]:
    from faster_whisper import WhisperModel

    t0 = time.perf_counter()
    whisper = WhisperModel(
        modelo, device=dispositivo, compute_type="float16" if dispositivo == "cuda" else "int8"
    )
    carga = time.perf_counter() - t0
    t1 = time.perf_counter()
    segmentos, info = whisper.transcribe(
        audio,
        language="es",
        beam_size=5,
        word_timestamps=True,
        vad_filter=True,
        condition_on_previous_text=False,  # evita bucles de repetición en audios largos
    )
    palabras = [PalabraH(w.word, w.start, w.end, w.probability) for s in segmentos for w in (s.words or [])]
    return palabras, {"carga_s": carga, "tiempo_s": time.perf_counter() - t1, "idioma": info.language}


def _diarizar(audio, dispositivo: str) -> tuple[list[tuple[str, float, float]], dict]:
    import torch
    from pyannote.audio import Pipeline

    token = os.environ.get("HF_TOKEN")
    if not token:
        raise SystemExit("Falta la variable de entorno HF_TOKEN (token de lectura de Hugging Face).")
    t0 = time.perf_counter()
    clave = ("pyannote", dispositivo)
    if clave not in _MODELOS:
        pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization-community-1", token=token)
        pipeline.to(torch.device(dispositivo))
        _MODELOS[clave] = pipeline
    pipeline = _MODELOS[clave]
    carga = time.perf_counter() - t0
    t1 = time.perf_counter()
    salida = pipeline(
        {"waveform": torch.from_numpy(audio).unsqueeze(0), "sample_rate": 16000},
        min_speakers=2,
        max_speakers=3,
    )
    diar = getattr(salida, "exclusive_speaker_diarization", salida)
    turnos = [(h, s.start, s.end) for s, _, h in diar.itertracks(yield_label=True)]
    return turnos, {"carga_s": carga, "tiempo_s": time.perf_counter() - t1}


def preanotar(
    fragmento: str,
    datos: Path,
    modelo: str = "large-v3",
    dispositivo: str | None = None,
    sobrescribir: bool = False,
) -> Path | None:
    from ..audio.fuente_archivo import leer_wav
    from .banco import localizar_audio
    from .equipo import describir

    dir_ref = datos / "referencias"
    dir_ref.mkdir(parents=True, exist_ok=True)
    borrador = dir_ref / f"{fragmento}_borrador.txt"
    referencia = dir_ref / f"{fragmento}_referencia.txt"
    if borrador.exists() and not sobrescribir:
        print(f"· {fragmento}: ya tiene borrador (usa --sobrescribir para rehacerlo)")
        return None
    if dispositivo is None:
        import torch

        dispositivo = "cuda" if torch.cuda.is_available() else "cpu"

    ruta_audio = localizar_audio(datos / "audio", fragmento)
    audio = leer_wav(ruta_audio)
    dur = len(audio) / 16000
    print(f"→ {fragmento}: {ruta_audio.name} ({dur / 60:.1f} min) · {modelo} en {dispositivo}", flush=True)
    palabras, info_asr = _transcribir(audio, modelo, dispositivo)
    print(f"   ASR: {len(palabras)} palabras en {info_asr['tiempo_s']:.0f} s", flush=True)
    turnos, info_diar = _diarizar(audio, dispositivo)
    print(f"   Diarización: {len(turnos)} turnos en {info_diar['tiempo_s']:.0f} s", flush=True)

    suavizar(asignar_hablantes(palabras, turnos))
    lineas = agrupar_lineas(palabras)
    roles = asignar_roles(lineas)
    turnos_ref = a_turnos(lineas, roles)

    cabecera = (
        f"Borrador automático de {fragmento} · {datetime.now():%Y-%m-%d %H:%M} · faster-whisper {modelo} + "
        "pyannote community-1\n"
        "Formato: [inicio - fin] ROL: texto   (normas en dataset/NORMAS_ANOTACION.md)"
    )
    R.escribir(borrador, turnos_ref, cabecera=cabecera)
    if not referencia.exists() or sobrescribir:
        R.escribir(
            referencia,
            turnos_ref,
            cabecera=f"{MARCA_SIN_REVISAR}  ← borra esta línea cuando termines de corregir\n{cabecera}",
        )
    dudas = [p for p in palabras if p.prob < UMBRAL_DUDA]
    (dir_ref / f"{fragmento}_dudas.txt").write_text(
        f"# {fragmento}: {len(dudas)} palabras con probabilidad < {UMBRAL_DUDA} (revísalas primero)\n"
        + "".join(f"[{R.marca(p.inicio)}] {p.texto.strip()}  ({p.prob:.2f})\n" for p in dudas),
        encoding="utf-8",
    )
    (dir_ref / f"{fragmento}_preanotacion.json").write_text(
        json.dumps(
            {
                "fragmento": fragmento,
                "audio": ruta_audio.name,
                "duracion_s": dur,
                "modelo_asr": modelo,
                "modelo_diarizacion": "pyannote/speaker-diarization-community-1",
                "dispositivo": dispositivo,
                "asr": info_asr,
                "diarizacion": info_diar,
                "roles": roles,
                "equipo": describir(),
                "palabras": [asdict(p) for p in palabras],
            },
            ensure_ascii=False,
            indent=1,
        ),
        encoding="utf-8",
    )
    print(f"   ✓ {len(turnos_ref)} líneas · roles {roles} · {len(dudas)} palabras dudosas", flush=True)
    return borrador
