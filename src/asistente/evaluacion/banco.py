"""Banco de evaluación (tarjeta 1.3, RF-38): reproduce fragmentos del dataset como si fueran el
micrófono, ejecuta la sesión en directo con los motores elegidos y calcula WER, DER, acierto de
rol y latencia. Guarda un informe JSON + Markdown reproducible (fecha, equipo y configuración).

Dos modos de reloj:
- **Tiempo real** (`tiempo_real=True`): el audio se entrega a su ritmo y la latencia es reloj de
  pared menos el instante en que sonó el audio. Es la prueba definitiva, pero tarda lo que dura
  el audio.
- **Simulado con cómputo** (`tiempo_real=False`, tarjetas 1.1/1.2): el audio se entrega tan
  rápido como se pueda y la latencia se reconstruye con el tiempo de cómputo medido de cada
  llamada (ver `cronometro.py`). Permite comparar muchos candidatos en una fracción del tiempo.
"""

from __future__ import annotations

import asyncio
import json
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

from ..audio.fuente_archivo import FuenteArchivo, leer_wav
from ..audio.ganancia import ConGanancia, GananciaAutomatica
from ..nucleo.modelos import FRECUENCIA_MUESTREO
from ..nucleo.orquestador import EventoSalida, SesionDirecto
from . import equipo, metricas, recursos
from . import referencias as R
from .cronometro import ASRCronometrado, DiarizadorCronometrado
from .normalizacion import VERSION_NORMALIZACION
from .registro import DIARIZADORES, MOTORES_ASR


@dataclass
class ConfigEvaluacion:
    fragmentos: list[str]
    asr: str = "oraculo"
    diarizador: str = "oraculo"
    tiempo_real: bool = True
    velocidad: float = 1.0
    tam_bloque_s: float = 0.1
    limite_s: float | None = None
    dir_audio: str = "/datos/audio"
    dir_referencias: str = "/datos/referencias"
    opciones: dict = field(default_factory=dict)
    agc: bool = False
    """Control automático de ganancia antes de los motores (experimento para voces de bajo nivel)."""
    huella_s: float = 15.0
    """Segundos de voz del entrevistador para `registrar_huella()` si el diarizador la necesita."""


class _ASRNulo:
    nombre = "ninguno"

    def procesar(self, bloque):
        return []

    def finalizar(self):
        return []


@dataclass
class ResultadoFragmento:
    fragmento: str
    duracion_s: float
    wer: dict | None
    der: dict | None
    acierto_rol: float | None
    latencia_confirmado: dict
    latencia_parcial: dict
    segundos_reloj: float
    factor_tiempo_real: float
    hipotesis: str
    segundos_excluidos: float = 0.0
    modo_latencia: str = "tiempo real"
    rtf_computo_asr: float | None = None
    rtf_computo_diarizador: float | None = None
    latencia_diarizador: dict = field(default_factory=dict)


def localizar_audio(dir_audio: str | Path, fragmento: str) -> Path:
    candidatos = sorted(Path(dir_audio).glob(f"{fragmento}_*.wav")) + sorted(
        Path(dir_audio).glob(f"{fragmento}.wav")
    )
    if not candidatos:
        raise FileNotFoundError(f"No hay audio para {fragmento} en {dir_audio}")
    return candidatos[0]


def localizar_referencia(dir_ref: str | Path, fragmento: str) -> Path:
    ruta = Path(dir_ref) / f"{fragmento}_referencia.txt"
    if not ruta.exists():
        raise FileNotFoundError(
            f"Falta la referencia corregida {ruta}. Se genera a partir del borrador de la tarjeta 1.7."
        )
    if R.sin_revisar(ruta):
        raise ValueError(f"{ruta.name} aún está marcada «SIN REVISAR»: no se puede evaluar con un borrador.")
    return ruta


async def evaluar_fragmento(
    cfg: ConfigEvaluacion, fragmento: str, audio: Path, ref: list[R.Turno]
) -> ResultadoFragmento:
    zonas = R.zonas_excluidas(ref)
    duracion = None
    if cfg.limite_s is not None:
        # Se corta al final del último turno completo para no penalizar palabras a medias.
        ref = [t for t in ref if t.fin <= cfg.limite_s]
        if not ref:
            raise ValueError(f"{fragmento}: ningún turno de la referencia termina antes de {cfg.limite_s} s")
        duracion = min(cfg.limite_s, ref[-1].fin + 0.3)
    fuente = FuenteArchivo(
        audio,
        tam_bloque_s=cfg.tam_bloque_s,
        tiempo_real=cfg.tiempo_real,
        velocidad=cfg.velocidad,
        duracion_s=duracion,
    )
    asr = MOTORES_ASR[cfg.asr](ref, cfg.opciones)
    diar = DIARIZADORES[cfg.diarizador](ref, cfg.opciones)
    if diar is not None and getattr(diar, "necesita_huella", False):
        diar.registrar_huella(audio_huella(audio, ref, cfg.huella_s))
    sin_asr = asr is None
    asr = asr or _ASRNulo()
    if cfg.agc:
        asr = ConGanancia(asr, GananciaAutomatica())
        if diar is not None:
            diar = ConGanancia(diar, GananciaAutomatica())
    simulado = not cfg.tiempo_real
    if simulado:
        asr = ASRCronometrado(asr, fuente.duracion)
        if diar is not None:
            diar = DiarizadorCronometrado(diar, fuente.duracion)
    eventos: list[EventoSalida] = []
    sesion = SesionDirecto(fuente, asr, diar, eventos.append)
    t0 = time.perf_counter()
    await sesion.ejecutar()
    reloj = time.perf_counter() - t0

    lat_conf, lat_parc = [], []
    if simulado:
        lat_conf, lat_parc = asr.latencias(True), asr.latencias(False)
    else:
        for e in eventos:
            if e.tipo == "asr" and e.datos.fin != float("inf"):
                # Segundos de reloj; solo comparables con el uso real a velocidad ×1.
                for fin in _fines(e.datos):
                    retraso = e.t_reloj - fuente.reloj_de_audio(min(fin, fuente.duracion))
                    (lat_conf if e.datos.confirmado else lat_parc).append(retraso)

    confirmados = [e.datos for e in eventos if e.tipo == "asr" and e.datos.confirmado]
    hipotesis = texto_hipotesis(confirmados, zonas)
    # DER y rol se miden sobre los turnos que emite el diarizador (no sobre los segmentos con
    # texto), para evaluar la diarización con independencia del ASR.
    hip_turnos = [t for e in eventos if e.tipo == "turnos" for t in e.datos]
    ref_turnos = R.a_turnos_hablante(ref)

    return ResultadoFragmento(
        fragmento=fragmento,
        duracion_s=fuente.duracion,
        wer=None if sin_asr else metricas.wer(R.texto_completo(ref), hipotesis),
        der=metricas.der(ref_turnos, hip_turnos, duracion=fuente.duracion, excluir=zonas)
        if diar is not None
        else None,
        acierto_rol=metricas.acierto_rol(ref_turnos, hip_turnos) if diar is not None else None,
        latencia_confirmado=metricas.resumen_latencias(lat_conf),
        latencia_parcial=metricas.resumen_latencias(lat_parc),
        segundos_reloj=reloj,
        factor_tiempo_real=reloj / fuente.duracion,
        hipotesis=hipotesis,
        segundos_excluidos=sum(min(b, fuente.duracion) - a for a, b in zonas if a < fuente.duracion),
        modo_latencia="simulada con cómputo" if simulado else "tiempo real",
        rtf_computo_asr=asr.reloj.computo_total / fuente.duracion if simulado and not sin_asr else None,
        rtf_computo_diarizador=diar.reloj.computo_total / fuente.duracion if simulado and diar else None,
        latencia_diarizador=metricas.resumen_latencias(diar.latencias()) if simulado and diar else {"n": 0},
    )


def _fines(ev) -> list[float]:
    """Instantes de fin de cada palabra del evento (latencia por palabra, como Macháček et al.)."""
    return [p.fin for p in ev.palabras] if ev.palabras else [ev.fin]


def audio_huella(audio: Path, ref: list[R.Turno], segundos: float):
    """Primeros `segundos` de voz del entrevistador según la referencia (simula el registro previo).

    Limitación: en el sistema real la huella se graba antes de la entrevista; aquí sale de la
    propia grabación, lo que es algo optimista (mismo canal y sesión).
    """
    import numpy as np

    x = leer_wav(audio)
    zonas = R.zonas_excluidas(ref)
    trozos, total = [], 0.0
    for t in R.a_turnos_hablante(ref):
        if t.hablante != "ENTREVISTADOR" or R.en_zona((t.inicio + t.fin) / 2, zonas):
            continue
        dur = min(t.fin - t.inicio, segundos - total)
        trozos.append(x[int(t.inicio * FRECUENCIA_MUESTREO) : int((t.inicio + dur) * FRECUENCIA_MUESTREO)])
        total += dur
        if total >= segundos:
            break
    if not trozos:
        raise ValueError("La referencia no tiene turnos de ENTREVISTADOR para la huella")
    return np.concatenate(trozos)


def texto_hipotesis(confirmados, zonas: list[tuple[float, float]]) -> str:
    """Texto confirmado en orden, sin las palabras que caen en zonas EXCLUIR de la referencia."""
    palabras = []
    for ev in sorted(confirmados, key=lambda e: e.inicio):
        if ev.palabras:
            palabras += [p.texto for p in ev.palabras if not R.en_zona((p.inicio + p.fin) / 2, zonas)]
        elif not R.en_zona((ev.inicio + ev.fin) / 2, zonas):
            palabras.append(ev.texto)
    return " ".join(palabras)


def ejecutar(cfg: ConfigEvaluacion, dir_salida: str | Path) -> Path:
    """Evalúa todos los fragmentos y guarda el informe. Devuelve la carpeta del informe."""
    resultados = []
    with recursos.MonitorGPU() as gpu:
        for frag in cfg.fragmentos:
            audio = localizar_audio(cfg.dir_audio, frag)
            ref = R.leer(localizar_referencia(cfg.dir_referencias, frag))
            print(
                f"Evaluando {frag} ({audio.name}) · ASR={cfg.asr} · diarizador={cfg.diarizador}", flush=True
            )
            resultados.append(asyncio.run(evaluar_fragmento(cfg, frag, audio, ref)))
    uso = {"vram_incremento_mb": gpu.incremento_mb, "ram_pico_mb": recursos.ram_pico_mb()}
    return guardar_informe(cfg, resultados, dir_salida, uso)


def _media(valores):
    valores = [v for v in valores if v is not None]
    return sum(valores) / len(valores) if valores else None


def guardar_informe(
    cfg: ConfigEvaluacion,
    resultados: list[ResultadoFragmento],
    dir_salida: str | Path,
    uso: dict | None = None,
) -> Path:
    ahora = datetime.now()
    sufijo = "_agc" if cfg.agc else ""
    carpeta = Path(dir_salida) / f"{ahora:%Y-%m-%d_%H%M%S}_{cfg.asr}_{cfg.diarizador}{sufijo}"
    carpeta.mkdir(parents=True, exist_ok=True)
    con_wer = [r for r in resultados if r.wer]
    total_ref = sum(r.wer["palabras_referencia"] for r in con_wer)
    errores = sum(r.wer["sustituciones"] + r.wer["borrados"] + r.wer["inserciones"] for r in con_wer)
    agregado = {
        "wer_global": errores / total_ref if total_ref else None,
        "der_medio": _media([r.der["der"] for r in resultados if r.der]),
        "acierto_rol_medio": _media([r.acierto_rol for r in resultados]),
        "latencia_confirmado_media_s": _media([r.latencia_confirmado.get("media_s") for r in resultados]),
        "factor_tiempo_real_medio": _media([r.factor_tiempo_real for r in resultados]),
        "latencia_confirmado_p90_media_s": _media([r.latencia_confirmado.get("p90_s") for r in resultados]),
        "latencia_parcial_media_s": _media([r.latencia_parcial.get("media_s") for r in resultados]),
        "latencia_diarizador_media_s": _media([r.latencia_diarizador.get("media_s") for r in resultados]),
        "rtf_computo_asr_medio": _media([r.rtf_computo_asr for r in resultados]),
        "rtf_computo_diarizador_medio": _media([r.rtf_computo_diarizador for r in resultados]),
        **(uso or {}),
    }
    # Las hipótesis (texto transcrito de entrevistas) son datos derivados del audio: van con los datos,
    # fuera del repositorio (RNF-12). En el informe solo quedan las métricas.
    dir_privado = Path(cfg.dir_audio).parent / "evaluaciones" / carpeta.name
    dir_privado.mkdir(parents=True, exist_ok=True)
    fragmentos = []
    for r in resultados:
        d = asdict(r)
        (dir_privado / f"{r.fragmento}_hipotesis.txt").write_text(d.pop("hipotesis") + "\n", encoding="utf-8")
        fragmentos.append(d)
    informe = {
        "fecha": ahora.isoformat(timespec="seconds"),
        "configuracion": asdict(cfg),
        "normalizacion_wer": VERSION_NORMALIZACION,
        "collar_der_s": metricas.COLLAR_S,
        "equipo": equipo.describir(),
        "agregado": agregado,
        "hipotesis_en": str(dir_privado),
        "fragmentos": fragmentos,
    }
    (carpeta / "informe.json").write_text(json.dumps(informe, indent=2, ensure_ascii=False), encoding="utf-8")
    (carpeta / "informe.md").write_text(_markdown(informe), encoding="utf-8")
    return carpeta


def _f(x, pct=False, dec=3):
    if x is None:
        return "—"
    return f"{x * 100:.1f} %" if pct else f"{x:.{dec}f}"


def _markdown(inf: dict) -> str:
    c, a, eq = inf["configuracion"], inf["agregado"], inf["equipo"]
    lineas = [
        f"# Evaluación · ASR `{c['asr']}` · diarizador `{c['diarizador']}` · {inf['fecha']}",
        "",
        f"- **Fragmentos:** {', '.join(c['fragmentos'])}"
        + (f" (primeros {c['limite_s']} s)" if c["limite_s"] else ""),
        f"- **Fuente:** {'tiempo real' if c['tiempo_real'] else 'acelerada (latencia simulada con cómputo)'}, "
        f"velocidad ×{c['velocidad']}, bloques de {c['tam_bloque_s'] * 1000:.0f} ms",
        f"- **Equipo:** {eq.get('procesador')} · {eq.get('gpu', 'sin GPU')} · RAM {eq.get('ram_gb')} GB · "
        f"Docker: {'sí' if eq.get('docker') else 'no'}",
        f"- **Métricas:** WER con normalización v{inf['normalizacion_wer']}; DER con collar de "
        f"{inf['collar_der_s']} s sin excluir solapes",
        "",
        "## Resultado agregado",
        "",
        "| WER global | DER medio | Acierto de rol | Latencia confirmado media / p90 | Latencia parcial | "
        "Latencia diarización | RTF cómputo ASR / diar. | VRAM (+MB) | RAM pico (MB) |",
        "|---|---|---|---|---|---|---|---|---|",
        f"| {_f(a['wer_global'], True)} | {_f(a['der_medio'], True)} | {_f(a['acierto_rol_medio'], True)} | "
        f"{_f(a['latencia_confirmado_media_s'], dec=2)} / {_f(a.get('latencia_confirmado_p90_media_s'), dec=2)} s | "
        f"{_f(a.get('latencia_parcial_media_s'), dec=2)} s | {_f(a.get('latencia_diarizador_media_s'), dec=2)} s | "
        f"{_f(a.get('rtf_computo_asr_medio'), dec=3)} / {_f(a.get('rtf_computo_diarizador_medio'), dec=3)} | "
        f"{_f(a.get('vram_incremento_mb'), dec=0)} | {_f(a.get('ram_pico_mb'), dec=0)} |",
        "",
        "## Por fragmento",
        "",
        "| Fragmento | Duración (excluida) | WER | S / B / I | DER | Confusión | Acierto de rol | Latencia media / p90 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in inf["fragmentos"]:
        w, d, lc = r["wer"] or {}, r["der"] or {}, r["latencia_confirmado"]
        lineas.append(
            f"| {r['fragmento']} | {r['duracion_s']:.0f} s ({r['segundos_excluidos']:.0f} s) | {_f(w.get('wer'), True)} | "
            f"{w.get('sustituciones', '—')} / {w.get('borrados', '—')} / {w.get('inserciones', '—')} | {_f(d.get('der'), True)} | "
            f"{_f(d.get('confusion'), True)} | {_f(r['acierto_rol'], True)} | "
            f"{_f(lc.get('media_s'), dec=2)} / {_f(lc.get('p90_s'), dec=2)} s |"
        )
    lineas += [
        "",
        "Datos completos en `informe.json`. El texto transcrito de cada fragmento se guarda fuera del "
        f"repositorio, en `{inf['hipotesis_en']}`.",
        "",
    ]
    return "\n".join(lineas)
