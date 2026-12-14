"""Busca vídeos candidatos para el dataset y descarga su audio (tarjeta 0.5).

  buscar     -> /datos/busqueda_youtube.tsv  (id, duración, canal, título, url) de varias búsquedas
  descargar  -> lee /datos/descargas_youtube.txt ("E07 https://...") y guarda el audio en /datos/originales/
"""
import subprocess
import sys
from pathlib import Path

DATOS = Path("/datos")
BUSQUEDAS = [
    "simulacro de entrevista de trabajo",
    "simulación entrevista de trabajo completa",
    "simulacro entrevista laboral reclutador",
    "entrevista de trabajo real grabada",
    "mock interview en español entrevista de trabajo",
    "entrevista técnica simulada programador",
    "simulacro de entrevista con recruiters reales",
    "role play entrevista de selección de personal",
]
YTDLP = ["yt-dlp", "--js-runtimes", "node", "--no-warnings"]


def buscar() -> None:
    vistos, filas = set(), []
    for q in BUSQUEDAS:
        print(f"Buscando: {q}", flush=True)
        r = subprocess.run(YTDLP + ["--flat-playlist", "--print",
                                    "%(id)s\t%(duration)s\t%(channel)s\t%(title)s", f"ytsearch30:{q}"],
                           capture_output=True, text=True)
        for linea in r.stdout.splitlines():
            p = linea.split("\t")
            if len(p) < 4 or p[0] in vistos:
                continue
            vistos.add(p[0])
            try:
                dur = int(float(p[1]))
            except ValueError:
                dur = 0
            filas.append((dur, p[0], p[2], p[3]))
    filas.sort(key=lambda f: -f[0])
    salida = DATOS / "busqueda_youtube.tsv"
    with open(salida, "w", encoding="utf-8") as f:
        f.write("id\tduracion_min\tcanal\ttitulo\turl\n")
        for dur, vid, canal, titulo in filas:
            f.write(f"{vid}\t{dur / 60:.1f}\t{canal}\t{titulo}\thttps://www.youtube.com/watch?v={vid}\n")
    print(f"{len(filas)} vídeos en {salida}")


def descargar() -> None:
    lista = DATOS / "descargas_youtube.txt"
    destino = DATOS / "originales"
    destino.mkdir(exist_ok=True)
    errores = 0
    for linea in lista.read_text(encoding="utf-8").splitlines():
        if not linea.strip() or linea.startswith("#"):
            continue
        eid, url = linea.split()[:2]
        print(f"Descargando {eid}: {url}", flush=True)
        r = subprocess.run(YTDLP + ["-f", "bestaudio", "--write-info-json", "-o",
                                    str(destino / f"{eid}_youtube.%(ext)s"), url])
        errores += r.returncode != 0
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    {"buscar": buscar, "descargar": descargar}[sys.argv[1]]()
