"""Formato de las transcripciones de referencia (y de los borradores de pre-anotación).

Un fichero `EXX_referencia.txt` tiene una línea por turno de habla:

    [00:12.3 - 00:18.9] ENTREVISTADOR: ¿Y después de aquello qué hizo?
    [00:19.2 - 00:31.0] ENTREVISTADO: Bueno, en 2019 cambié de empresa {risas} porque…

- Tiempos `mm:ss.s` (o `hh:mm:ss.s`) de inicio y fin del turno.
- Rol: ENTREVISTADOR, ENTREVISTADO u OTRO (si interviene una tercera persona).
- Las líneas vacías y las que empiezan por `#` se ignoran (sirven para comentarios).
- Anotaciones entre llaves ({risas}, {inaudible}, {solape}…): se ignoran al calcular el WER.
- `[inicio - fin] EXCLUIR: motivo` marca un tramo con voz que no se ha podido anotar (p. ej. un
  hablante casi inaudible). Se excluye de la evaluación: ni la referencia ni las palabras del sistema
  en ese tramo cuentan para el WER, y el tramo sale del intervalo evaluado del DER.

De este fichero se derivan el texto de referencia (WER) y el RTTM (DER). Normas completas
en `dataset/NORMAS_ANOTACION.md`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from ..nucleo.modelos import Palabra, TurnoHablante

ROLES = ("ENTREVISTADOR", "ENTREVISTADO", "OTRO")
EXCLUIR = "EXCLUIR"
_LINEA = re.compile(
    r"^\[(?P<ini>[\d:.,]+)\s*-\s*(?P<fin>[\d:.,]+)\]\s*(?P<rol>[A-ZÁÉÍÓÚÑ_]+)\s*:\s*(?P<texto>.*)$"
)


class ErrorFormato(ValueError):
    pass


@dataclass(frozen=True)
class Turno:
    inicio: float
    fin: float
    rol: str
    texto: str
    linea: int = 0


def segundos(marca: str) -> float:
    partes = marca.replace(",", ".").split(":")
    total = 0.0
    for p in partes:
        total = total * 60 + float(p)
    return total


def marca(seg: float) -> str:
    m, s = divmod(max(0.0, seg), 60)
    if m >= 60:
        h, m = divmod(m, 60)
        return f"{int(h):d}:{int(m):02d}:{s:04.1f}"
    return f"{int(m):02d}:{s:04.1f}"


def leer(ruta: str | Path) -> list[Turno]:
    """Lee y valida un fichero de referencia; lanza `ErrorFormato` con todas las líneas erróneas."""
    turnos, errores = [], []
    for n, cruda in enumerate(Path(ruta).read_text(encoding="utf-8").splitlines(), start=1):
        linea = cruda.strip()
        if not linea or linea.startswith("#"):
            continue
        m = _LINEA.match(linea)
        if not m:
            errores.append(f"línea {n}: formato no reconocido → {linea[:60]}")
            continue
        ini, fin, rol = segundos(m["ini"]), segundos(m["fin"]), m["rol"].upper()
        if rol not in ROLES and rol != EXCLUIR:
            errores.append(f"línea {n}: rol «{rol}» no válido (usa {', '.join(ROLES)} o {EXCLUIR})")
        if fin <= ini:
            errores.append(f"línea {n}: el fin ({m['fin']}) no es posterior al inicio ({m['ini']})")
        turnos.append(Turno(ini, fin, rol, m["texto"].strip(), n))
    for a, b in zip(turnos, turnos[1:], strict=False):
        if b.inicio < a.inicio:
            errores.append(f"línea {b.linea}: empieza antes que la línea {a.linea} (orden temporal)")
    if errores:
        raise ErrorFormato("\n".join(errores))
    return turnos


def sin_revisar(ruta: str | Path) -> bool:
    """True si el fichero conserva la marca «# ESTADO: SIN REVISAR» que pone la pre-anotación."""
    return any(
        linea.startswith("#") and "SIN REVISAR" in linea.upper()
        for linea in Path(ruta).read_text(encoding="utf-8").splitlines()
    )


def escribir(ruta: str | Path, turnos: list[Turno], cabecera: str = "") -> None:
    lineas = [f"# {c}" for c in cabecera.splitlines()] if cabecera else []
    lineas += [f"[{marca(t.inicio)} - {marca(t.fin)}] {t.rol}: {t.texto}" for t in turnos]
    Path(ruta).write_text("\n".join(lineas) + "\n", encoding="utf-8")


def texto_completo(turnos: list[Turno], hasta: float | None = None) -> str:
    return " ".join(t.texto for t in turnos if t.rol != EXCLUIR and (hasta is None or t.fin <= hasta))


def zonas_excluidas(turnos: list[Turno]) -> list[tuple[float, float]]:
    """Tramos marcados EXCLUIR, fusionados y ordenados."""
    zonas = sorted((t.inicio, t.fin) for t in turnos if t.rol == EXCLUIR)
    fusion: list[tuple[float, float]] = []
    for a, b in zonas:
        if fusion and a <= fusion[-1][1]:
            fusion[-1] = (fusion[-1][0], max(fusion[-1][1], b))
        else:
            fusion.append((a, b))
    return fusion


def en_zona(t: float, zonas: list[tuple[float, float]]) -> bool:
    return any(a <= t <= b for a, b in zonas)


def a_turnos_hablante(turnos: list[Turno], hasta: float | None = None) -> list[TurnoHablante]:
    out = []
    for t in turnos:
        if t.rol == EXCLUIR or (hasta is not None and t.inicio >= hasta):
            continue
        out.append(TurnoHablante(t.rol, t.inicio, t.fin if hasta is None else min(t.fin, hasta)))
    return out


def a_rttm(turnos: list[Turno], nombre: str) -> str:
    return "".join(
        f"SPEAKER {nombre} 1 {t.inicio:.3f} {t.fin - t.inicio:.3f} <NA> <NA> {t.rol} <NA> <NA>\n"
        for t in turnos
        if t.rol != EXCLUIR
    )


def a_uem(turnos: list[Turno], nombre: str, duracion: float) -> str:
    """Intervalos evaluables (formato UEM de NIST): todo el audio menos las zonas EXCLUIR."""
    lineas, t0 = [], 0.0
    for a, b in zonas_excluidas(turnos):
        if a > t0:
            lineas.append(f"{nombre} 1 {t0:.3f} {a:.3f}\n")
        t0 = max(t0, b)
    if duracion > t0:
        lineas.append(f"{nombre} 1 {t0:.3f} {duracion:.3f}\n")
    return "".join(lineas)


def palabras_aproximadas(turnos: list[Turno]) -> list[Palabra]:
    """Reparte las palabras de cada turno uniformemente en su intervalo (para el ASR oráculo)."""
    out = []
    for t in turnos:
        if t.rol == EXCLUIR:
            continue
        ws = re.sub(r"\{[^}]*\}", " ", t.texto).split()
        if not ws:
            continue
        paso = (t.fin - t.inicio) / len(ws)
        out += [Palabra(w, t.inicio + i * paso, t.inicio + (i + 1) * paso) for i, w in enumerate(ws)]
    return out
