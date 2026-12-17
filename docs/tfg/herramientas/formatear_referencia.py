"""Da formato a una referencia corregida a mano (tarjeta 1.7).

- Sitúa las líneas sin tiempo: primero por coincidencia aproximada con las palabras de large-v3
  (`EXX_preanotacion.json`) entre las líneas vecinas; si no aparecen, en la voz del hueco según el
  mapa de silencios de FFmpeg (silencedetect), con duración estimada por número de palabras.
- Recorta la línea anterior si se solapa con la que se acaba de situar.
- Convierte las notas del autor marcadas con *…* o las líneas `EXCLUIR:` sin tiempo en tramos EXCLUIR.
- Opcionalmente (--excluir-huecos) marca como EXCLUIR los huecos con voz no anotada.
- Quita la marca «SIN REVISAR» y añade una cabecera que documenta lo hecho.

Uso: python formatear_referencia.py ENTRADA SALIDA PREANOTACION.json SILENCIOS.txt DURACION [--excluir-huecos]
"""

import json
import re
import sys
from collections import Counter

from asistente.evaluacion import referencias as R

entrada, salida, ruta_json, ruta_sil, DUR = sys.argv[1:6]
DUR = float(DUR)
EXCLUIR_HUECOS = "--excluir-huecos" in sys.argv
P = json.load(open(ruta_json, encoding="utf-8"))["palabras"]
norm = lambda w: re.sub(r"[^\wáéíóúñü]", "", w.lower())  # noqa: E731
TOK = [norm(p["texto"]) for p in P]

sil = [float(x.split()[1]) for x in open(ruta_sil) if x.strip()]
pares = list(zip(sil[0::2], (sil[1::2] + [DUR])[: len(sil[0::2])], strict=False))
voz, t0 = [], 0.0
for a, b in pares:
    if a > t0:
        voz.append((t0, a))
    t0 = b
if t0 < DUR:
    voz.append((t0, DUR))


def voz_en(a, b):
    return [(max(x, a), min(y, b)) for x, y in voz if min(y, b) - max(x, a) > 0.15]


pat = re.compile(r"^\[([\d:.,]+)\s*-\s*([\d:.,]+)\]\s*([A-ZÁÉÍÓÚÑ]+)\s*:\s*(.*)$")
sin = re.compile(r"^\s*([A-ZÁÉÍÓÚÑ]+)\s*:\s*(.*)$")
items, cabecera = [], []
for linea in open(entrada, encoding="utf-8").read().replace("\r\n", "\n").splitlines():
    if linea.startswith("#") or not linea.strip():
        if linea.startswith("#") and "SIN REVISAR" not in linea:
            cabecera.append(linea.lstrip("# ").rstrip())
        continue
    if m := pat.match(linea.strip()):
        items.append({"ini": R.segundos(m[1]), "fin": R.segundos(m[2]), "rol": m[3], "texto": m[4].strip(), "origen": "autor"})
    elif m := sin.match(linea.strip()):
        items.append({"ini": None, "fin": None, "rol": m[1], "texto": m[2].strip(), "origen": "sin_tiempo"})
    else:
        raise SystemExit(f"Línea no reconocida: {linea}")


def localizar(texto, a, b):
    """Ventana de palabras de large-v3 en [a, b] que mejor coincide con el texto (≥ 50 % de sus palabras)."""
    ws = [norm(w) for w in texto.split() if norm(w)]
    idx = [i for i, p in enumerate(P) if a - 0.5 <= p["inicio"] <= b + 0.5]
    if not ws or not idx:
        return None
    mejor = (0.0, None)
    for largo in {max(1, round(len(ws) * f)) for f in (0.7, 0.85, 1.0, 1.15, 1.3)}:
        for k in range(len(idx) - largo + 1):
            v = [TOK[i] for i in idx[k : k + largo]]
            comunes = sum((Counter(ws) & Counter(v)).values())
            puntos = comunes / max(len(ws), largo)
            if puntos > mejor[0]:
                mejor = (puntos, (idx[k], idx[k + largo - 1]))
    if mejor[0] >= 0.5:
        i, j = mejor[1]
        return P[i]["inicio"], P[j]["fin"], mejor[0]
    return None


i = 0
while i < len(items):
    if items[i]["ini"] is not None:
        i += 1
        continue
    j = i
    while j < len(items) and items[j]["ini"] is None:
        j += 1
    prev = items[i - 1] if i > 0 else None
    b = items[j]["ini"] if j < len(items) else DUR
    a = prev["ini"] if prev else 0.0
    for k in range(i, j):
        it = items[k]
        if it["texto"].startswith("*") or it["rol"] == R.EXCLUIR:
            it["rol"], it["origen"] = R.EXCLUIR, "nota"
            it["texto"] = "nota del autor: " + it["texto"].strip("* ").lower() if it["texto"].startswith("*") else it["texto"]
            continue
        loc = localizar(it["texto"], a, b)
        if loc:
            it["ini"], it["fin"], it["origen"] = loc[0], loc[1], f"palabras ({loc[2]:.0%})"
            a = loc[1]
            if prev and prev["fin"] is not None and prev["fin"] > it["ini"] > prev["ini"]:
                antes = [p["fin"] for p in P if prev["ini"] <= p["inicio"] and p["fin"] <= it["ini"] + 0.01]
                prev["fin"] = max(antes) if antes else it["ini"]
            prev = it
    pend = [items[k] for k in range(i, j) if items[k]["ini"] is None]
    if pend:
        ha = max([x["fin"] for x in items[:i] if x["fin"] is not None] + [0.0])
        tramos = voz_en(ha, b)
        for it in pend:
            if it["rol"] == R.EXCLUIR:
                continue
            dur = max(0.8, len(it["texto"].split()) / 2.6)
            if not tramos:
                it["ini"], it["fin"] = ha + 0.1, min(b, ha + 0.1 + dur)
            else:
                ini, fin, resto = tramos[0][0], tramos[0][0], dur
                while tramos and resto > 0:
                    x, y = tramos[0]
                    usa = min(y - x, resto)
                    fin, resto = x + usa, resto - usa
                    tramos[0] = (fin, y)
                    if y - fin < 0.15:
                        tramos.pop(0)
                it["ini"], it["fin"] = ini, max(fin, ini + 0.3)
            it["origen"] = "estimado"
            ha = it["fin"]
        for it in pend:
            if it["rol"] == R.EXCLUIR:
                it["ini"], it["fin"] = (tramos[0][0], tramos[-1][1]) if tramos else (ha, b)
    i = j

items.sort(key=lambda x: x["ini"])
extra, cursor = [], 0.0
for x in items + [{"ini": DUR, "fin": DUR}]:
    if EXCLUIR_HUECOS and x["ini"] - cursor > 2.0:
        tr = voz_en(cursor + 0.3, x["ini"] - 0.3)
        hablado = sum(y - z for z, y in tr)
        if hablado >= 1.5:
            extra.append({"ini": tr[0][0], "fin": tr[-1][1], "rol": R.EXCLUIR, "texto": f"voz sin anotar ({hablado:.0f} s)", "origen": "hueco"})
    cursor = max(cursor, x["fin"])
items = sorted(items + extra, key=lambda x: x["ini"])
# Sin solapes entre líneas consecutivas del mismo hablante: recorta la anterior.
for x, y in zip(items, items[1:], strict=False):
    if y["ini"] < x["fin"] and x["rol"] == y["rol"]:
        x["fin"] = max(x["ini"] + 0.1, y["ini"])

turnos = [R.Turno(round(x["ini"], 1), round(max(x["fin"], x["ini"] + 0.1), 1), x["rol"], x["texto"]) for x in items]
origen = Counter(x["origen"].split(" ")[0] for x in items)
cabecera += [
    "Revisada a mano por el autor. Formato por Claude (docs/tfg/herramientas/formatear_referencia.py): "
    f"{origen.get('sin_tiempo', 0) + origen.get('palabras', 0) + origen.get('estimado', 0)} líneas sin tiempo situadas "
    f"({origen.get('palabras', 0)} con marcas por palabra de large-v3, {origen.get('estimado', 0)} estimadas en la voz del hueco).",
]
R.escribir(salida, turnos, cabecera="\n".join(cabecera))
t = R.leer(salida)
print(f"válida: {len([x for x in t if x.rol != R.EXCLUIR])} turnos, {len(R.texto_completo(t).split())} palabras, "
      f"{sum(b - a for a, b in R.zonas_excluidas(t)):.0f} s excluidos")
print("origen de los tiempos:", dict(Counter(x["origen"] for x in items)))
for x in items:
    if x["origen"] != "autor":
        print(f"  [{R.marca(x['ini'])} - {R.marca(x['fin'])}] {x['rol']:13} ({x['origen']}) {x['texto'][:70]}")
print("solapes entre hablantes:", [(a.linea, b.linea) for a, b in zip(t, t[1:], strict=False) if b.inicio < a.fin - 0.05])
