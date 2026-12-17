"""Normalización de texto para calcular el WER (normas en `dataset/NORMAS_ANOTACION.md`).

Se aplica igual a la referencia y a la hipótesis, para que el WER mida errores de
reconocimiento y no diferencias de formato:

1. Minúsculas y forma Unicode NFC (se conservan las tildes: «esta» y «está» son palabras distintas).
2. Se eliminan las anotaciones entre llaves de la referencia: {risas}, {inaudible}, {ruido}…
3. Los números en cifras pasan a palabras en castellano («2019» → «dos mil diecinueve»,
   «3,5» → «tres coma cinco», «20 %» → «veinte por ciento»), porque el ASR a veces escribe
   cifras y a veces letras.
4. Se eliminan los signos de puntuación (incluidos ¿ ¡ « » y guiones) y las muletillas no
   léxicas (eh, em, mm…). Las palabras reales («pues», «bueno», «o sea») se conservan.
5. Se colapsan los espacios.
"""

from __future__ import annotations

import re
import unicodedata

from num2words import num2words

VERSION_NORMALIZACION = 1

MULETILLAS = frozenset(
    {
        "eh",
        "ehh",
        "ehhh",
        "em",
        "emm",
        "ehm",
        "mm",
        "mmm",
        "hmm",
        "hm",
        "uh",
        "uhm",
        "um",
        "ah",
        "ahh",
        "aah",
    }
)

_ANOTACION = re.compile(r"\{[^}]*\}")
_PORCENTAJE = re.compile(r"(\d+(?:[.,]\d+)?)\s*%")
_NUMERO = re.compile(r"\d+(?:[.,]\d+)*")
_NO_PALABRA = re.compile(r"[^\w\s']|_", re.UNICODE)


def _numero_a_palabras(m: re.Match) -> str:
    s = m.group(0)
    # «1.500» y «1.500.000» son separadores de miles; «3,5» es decimal; «3.5» también se lee como decimal.
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", s):
        s = s.replace(".", "")
    entero, _, decimal = s.replace(".", ",").partition(",")
    try:
        texto = num2words(int(entero), lang="es")
        if decimal:
            texto += " coma " + (
                num2words(int(decimal), lang="es")
                if not decimal.startswith("0")
                else " ".join(num2words(int(d), lang="es") for d in decimal)
            )
        return f" {texto} "
    except (ValueError, OverflowError):
        return f" {s} "


def normalizar(texto: str) -> str:
    t = unicodedata.normalize("NFC", texto).lower()
    t = _ANOTACION.sub(" ", t)
    t = _PORCENTAJE.sub(lambda m: f"{m.group(1)} por ciento", t)
    t = _NUMERO.sub(_numero_a_palabras, t)
    t = t.replace("-", " ")
    t = _NO_PALABRA.sub(" ", t)
    palabras = [p.strip("'") for p in t.split()]
    return " ".join(p for p in palabras if p and p not in MULETILLAS)
