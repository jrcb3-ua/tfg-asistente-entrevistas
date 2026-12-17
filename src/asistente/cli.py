"""Línea de órdenes del asistente.

asistente info                                  versión, equipo y paquetes
asistente bd crear [--ruta R] [--dimension D]   crea la base de datos
asistente evaluar E01 E02 --asr oraculo ...     banco de evaluación (tarjeta 1.3)
asistente referencias validar E01 [E02 ...]     comprueba las referencias corregidas y genera el RTTM
asistente referencias preanotar E01 [...]       borradores con Whisper large-v3 + pyannote (tarjeta 1.7)
asistente modelos [vosk-model-es-0.42 ...]      descarga los modelos de Vosk (tarjeta 1.1)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import __version__

DATOS = Path(os.environ.get("ASISTENTE_DATOS", "/datos"))


def _info(_a) -> int:
    from .evaluacion import equipo

    print(json.dumps({"version": __version__, **equipo.describir()}, indent=2, ensure_ascii=False))
    return 0


def _bd_crear(a) -> int:
    from .persistencia.bd import crear_esquema, crear_motor

    ruta = Path(a.ruta)
    crear_esquema(crear_motor(ruta), dimension=a.dimension)
    print(f"Base de datos lista en {ruta}")
    return 0


def _evaluar(a) -> int:
    from .evaluacion.banco import ConfigEvaluacion, ejecutar
    from .evaluacion.registro import DIARIZADORES, MOTORES_ASR

    if a.asr not in MOTORES_ASR or a.diarizador not in DIARIZADORES:
        print(f"Motores disponibles: ASR {sorted(MOTORES_ASR)} · diarizador {sorted(DIARIZADORES)}")
        return 2
    cfg = ConfigEvaluacion(
        fragmentos=a.fragmentos,
        asr=a.asr,
        diarizador=a.diarizador,
        tiempo_real=not a.acelerado,
        velocidad=a.velocidad,
        limite_s=a.limite,
        dir_audio=str(DATOS / "audio"),
        dir_referencias=str(DATOS / "referencias"),
        opciones=json.loads(a.opciones),
        agc=a.agc,
    )
    carpeta = ejecutar(cfg, a.salida)
    print((carpeta / "informe.md").read_text(encoding="utf-8"))
    print(f"Informe guardado en {carpeta}")
    return 0


def _modelos(a) -> int:
    from .evaluacion.registro import DIR_MODELOS
    from .modelos import descargar_vosk

    descargar_vosk(Path(DIR_MODELOS) / "vosk", a.nombres or None)
    return 0


def _ref_validar(a) -> int:
    from .evaluacion import referencias as R

    fallos = 0
    for frag in a.fragmentos:
        ruta = DATOS / "referencias" / f"{frag}_referencia.txt"
        try:
            turnos = R.leer(ruta)
        except FileNotFoundError:
            print(f"✗ {frag}: no existe {ruta}")
            fallos += 1
            continue
        except R.ErrorFormato as e:
            print(f"✗ {frag}: errores de formato\n{e}")
            fallos += 1
            continue
        if R.sin_revisar(ruta):
            print(
                f"✗ {frag}: formato correcto, pero sigue marcada «SIN REVISAR» (borra esa línea al terminar)"
            )
            fallos += 1
            continue
        (DATOS / "referencias" / f"{frag}.rttm").write_text(R.a_rttm(turnos, frag), encoding="utf-8")
        zonas = R.zonas_excluidas(turnos)
        if zonas:
            dur = max(t.fin for t in turnos)
            try:
                from .audio.fuente_archivo import leer_wav
                from .evaluacion.banco import localizar_audio

                dur = len(leer_wav(localizar_audio(DATOS / "audio", frag))) / 16000
            except (FileNotFoundError, ValueError):
                pass
            (DATOS / "referencias" / f"{frag}.uem").write_text(R.a_uem(turnos, frag, dur), encoding="utf-8")
        roles = {r: sum(t.fin - t.inicio for t in turnos if t.rol == r) for r in (*R.ROLES, R.EXCLUIR)}
        print(
            f"✓ {frag}: {len(turnos)} turnos, {len(R.texto_completo(turnos).split())} palabras; "
            + ", ".join(f"{r.lower()} {s / 60:.1f} min" for r, s in roles.items() if s)
            + f" → {frag}.rttm"
            + (f" + {frag}.uem" if zonas else "")
        )
    return 1 if fallos else 0


def _ref_preanotar(a) -> int:
    from .evaluacion.preanotacion import preanotar

    for frag in a.fragmentos:
        preanotar(frag, DATOS, modelo=a.modelo, dispositivo=a.dispositivo, sobrescribir=a.sobrescribir)
    return 0


def construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="asistente", description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="orden", required=True)

    sub.add_parser("info", help="versión, equipo y paquetes").set_defaults(func=_info)

    bd = sub.add_parser("bd", help="base de datos").add_subparsers(dest="sub", required=True)
    c = bd.add_parser("crear", help="crea el esquema")
    c.add_argument("--ruta", default=str(DATOS / "app" / "asistente.db"))
    c.add_argument("--dimension", type=int, default=384, help="dimensión de los embeddings")
    c.set_defaults(func=_bd_crear)

    e = sub.add_parser("evaluar", help="banco de evaluación: WER, DER, acierto de rol y latencia")
    e.add_argument("fragmentos", nargs="+", help="IDs del dataset, p. ej. E01 E02")
    e.add_argument("--asr", default="oraculo")
    e.add_argument("--diarizador", default="oraculo")
    e.add_argument(
        "--acelerado",
        action="store_true",
        help="sin esperar al ritmo real; latencia simulada con el cómputo medido",
    )
    e.add_argument("--agc", action="store_true", help="control automático de ganancia antes de los motores")
    e.add_argument("--velocidad", type=float, default=1.0)
    e.add_argument("--limite", type=float, default=None, help="evaluar solo los primeros N segundos")
    e.add_argument("--opciones", default="{}", help="JSON con opciones para los motores")
    e.add_argument("--salida", default="docs/tfg/experimentos/evaluaciones")
    e.set_defaults(func=_evaluar)

    m = sub.add_parser("modelos", help="descarga los modelos de Vosk en castellano (tarjeta 1.1)")
    m.add_argument("nombres", nargs="*")
    m.set_defaults(func=_modelos)

    r = sub.add_parser("referencias", help="transcripciones de referencia del dataset (tarjeta 1.7)")
    rs = r.add_subparsers(dest="sub", required=True)
    v = rs.add_parser("validar", help="valida EXX_referencia.txt y genera EXX.rttm")
    v.add_argument("fragmentos", nargs="+")
    v.set_defaults(func=_ref_validar)
    pr = rs.add_parser(
        "preanotar", help="genera EXX_borrador.txt con Whisper + pyannote (necesita GPU y HF_TOKEN)"
    )
    pr.add_argument("fragmentos", nargs="+")
    pr.add_argument("--modelo", default="large-v3")
    pr.add_argument("--dispositivo", default=None)
    pr.add_argument("--sobrescribir", action="store_true")
    pr.set_defaults(func=_ref_preanotar)
    return p


def main(argv: list[str] | None = None) -> int:
    args = construir_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
