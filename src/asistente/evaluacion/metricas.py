"""Métricas del banco de evaluación: WER, DER, acierto de rol y latencia (RF-38).

- WER con `jiwer` sobre texto normalizado (`normalizacion.py`).
- DER con `pyannote.metrics` (implementación de referencia de la comunidad), con un
  *collar* de 0,25 s alrededor de cada frontera de la referencia y sin excluir los solapes.
  Es la configuración habitual (NIST RT); se documenta en cada informe.
- Acierto de rol: proporción del tiempo de voz de la referencia en que el sistema asigna el
  rol correcto (entrevistador/entrevistado). Complementa al DER, que permite cualquier
  correspondencia de etiquetas y no penaliza confundir los roles entre sí.
- Latencia: instante de reloj en que se publica un texto confirmado menos el instante en
  que terminó de sonar ese texto (solo válida con la fuente en tiempo real).
"""

from __future__ import annotations

from collections.abc import Sequence

import jiwer
import numpy as np
from pyannote.core import Annotation, Segment, Timeline
from pyannote.metrics.diarization import DiarizationErrorRate

from ..nucleo.modelos import TurnoHablante
from .normalizacion import normalizar

COLLAR_S = 0.25


def wer(referencia: str, hipotesis: str) -> dict:
    ref, hip = normalizar(referencia), normalizar(hipotesis)
    if not ref:
        raise ValueError("la referencia está vacía tras normalizar")
    r = jiwer.process_words(ref, hip)
    return {
        "wer": r.wer,
        "sustituciones": r.substitutions,
        "borrados": r.deletions,
        "inserciones": r.insertions,
        "aciertos": r.hits,
        "palabras_referencia": len(ref.split()),
    }


def _anotacion(turnos: Sequence[TurnoHablante], usar_rol: bool = False) -> Annotation:
    a = Annotation()
    for i, t in enumerate(turnos):
        if t.fin > t.inicio:
            a[Segment(t.inicio, t.fin), i] = t.rol.value if usar_rol else t.hablante
    return a


def der(
    referencia: Sequence[TurnoHablante],
    hipotesis: Sequence[TurnoHablante],
    collar: float = COLLAR_S,
    duracion: float | None = None,
    excluir: Sequence[tuple[float, float]] = (),
) -> dict:
    """DER sobre [0, duracion] menos las zonas excluidas (por defecto, hasta el final de ref. o hipótesis)."""
    fin = duracion or max([t.fin for t in [*referencia, *hipotesis]], default=0.0)
    tramos, t0 = [], 0.0
    for a, b in sorted(excluir):
        if a > t0:
            tramos.append(Segment(t0, min(a, fin)))
        t0 = max(t0, b)
    if fin > t0:
        tramos.append(Segment(t0, fin))
    metrica = DiarizationErrorRate(collar=collar, skip_overlap=False)
    detalle = metrica(_anotacion(referencia), _anotacion(hipotesis), uem=Timeline(tramos), detailed=True)
    total = detalle["total"] or 1.0
    return {
        "der": detalle["diarization error rate"],
        "confusion": detalle["confusion"] / total,
        "voz_no_detectada": detalle["missed detection"] / total,
        "falsa_alarma": detalle["false alarm"] / total,
        "segundos_referencia": detalle["total"],
        "collar_s": collar,
    }


def acierto_rol(
    referencia: Sequence[TurnoHablante], hipotesis: Sequence[TurnoHablante], paso: float = 0.01
) -> float:
    """Fracción del tiempo de voz de la referencia (con un único hablante) cuyo rol se acierta."""
    if not referencia:
        return float("nan")
    fin = max(t.fin for t in referencia)
    n = int(np.ceil(fin / paso)) + 1

    def rejilla(turnos, desde_hablante: bool):
        r = np.full(n, "", dtype=object)
        cuenta = np.zeros(n, dtype=int)
        for t in turnos:
            a, b = int(t.inicio / paso), int(min(t.fin, fin) / paso)
            etiqueta = t.hablante if desde_hablante else t.rol.value
            r[a:b] = etiqueta
            cuenta[a:b] += 1
        return r, cuenta

    ref, cuenta = rejilla(referencia, desde_hablante=True)  # en la referencia el «hablante» es el rol
    hip, _ = rejilla(hipotesis, desde_hablante=False)
    voz = cuenta == 1
    if not voz.any():
        return float("nan")
    ref_rol = np.char.lower(ref[voz].astype(str))
    return float(np.mean(ref_rol == hip[voz].astype(str)))


def resumen_latencias(latencias: Sequence[float]) -> dict:
    if not latencias:
        return {"n": 0}
    x = np.asarray(latencias)
    return {
        "n": int(x.size),
        "media_s": float(x.mean()),
        "mediana_s": float(np.median(x)),
        "p90_s": float(np.percentile(x, 90)),
        "max_s": float(x.max()),
    }
