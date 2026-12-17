"""Tarjeta 1.4: los fakes cumplen los puertos y el orquestador no se bloquea con un LLM lento."""

from __future__ import annotations

import time

import numpy as np

from asistente.audio.fuente_archivo import FuenteArchivo
from asistente.nucleo import puertos
from asistente.nucleo.fakes import (
    AlmacenMemoria,
    ASROraculo,
    DiarizadorOraculo,
    EmbeddingsHash,
    LLMFalso,
)
from asistente.nucleo.orquestador import PoliticaBloquesPorTiempo, SesionDirecto
from asistente.ui import mensajes as M


def test_fakes_cumplen_los_puertos(referencia, wav_sintetico):
    palabras, turnos = referencia
    assert isinstance(FuenteArchivo(wav_sintetico), puertos.FuenteAudio)
    assert isinstance(ASROraculo(palabras), puertos.MotorASR)
    assert isinstance(DiarizadorOraculo(turnos), puertos.Diarizador)
    assert isinstance(LLMFalso(), puertos.ProveedorLLM)
    assert isinstance(EmbeddingsHash(), puertos.ProveedorEmbeddings)
    assert isinstance(AlmacenMemoria(), puertos.AlmacenVectorial)


async def _ejecutar(wav, referencia, llm, velocidad=4.0, retraso=0.3):
    palabras, turnos = referencia
    eventos = []
    sesion = SesionDirecto(
        FuenteArchivo(wav, tiempo_real=True, velocidad=velocidad),
        ASROraculo(palabras, retraso=retraso),
        DiarizadorOraculo(turnos, retraso=retraso, rol_entrevistador="A"),
        eventos.append,
        llm=llm,
        politica_bloques=PoliticaBloquesPorTiempo(segundos=2.0),  # un bloque cada 2 s de audio: mucha carga
        max_trabajos_llm=1,
    )
    await sesion.ejecutar()
    return sesion, eventos


def _retraso_asr(sesion, eventos, velocidad):
    """Retraso (s de reloj) entre que suena el final de cada texto confirmado y su publicación."""
    return [
        e.t_reloj - (sesion.fuente.t_inicio_reloj + e.datos.fin / velocidad)
        for e in eventos
        if e.tipo == "asr" and e.datos.confirmado and e.datos.fin != float("inf")
    ]


async def test_llm_lento_no_bloquea_la_transcripcion(wav_sintetico, referencia):
    """RNF-05 (criterio literal): con un LLM simulado que tarda 10 s por llamada, la latencia del ASR
    no aumenta más de un 10 % respecto a la ejecución sin LLM. Audio a velocidad real (12 s)."""
    s_sin, ev_sin = await _ejecutar(wav_sintetico, referencia, None, velocidad=1.0, retraso=1.0)
    s_llm, ev_llm = await _ejecutar(
        wav_sintetico, referencia, LLMFalso(espera_s=10.0), velocidad=1.0, retraso=1.0
    )
    lat_sin = float(np.mean(_retraso_asr(s_sin, ev_sin, 1.0)))
    lat_llm = float(np.mean(_retraso_asr(s_llm, ev_llm, 1.0)))
    assert lat_llm <= lat_sin * 1.10, (lat_sin, lat_llm)
    # El texto llega completo en ambos casos.
    texto = lambda ev: " ".join(e.datos.texto for e in ev if e.tipo == "segmento")  # noqa: E731
    assert texto(ev_sin) == texto(ev_llm)
    # Con un LLM tan lento se descartan trabajos antiguos en lugar de acumularlos.
    assert s_llm.trabajos_llm_descartados > 0


async def test_segmentos_con_rol(wav_sintetico, referencia):
    _, eventos = await _ejecutar(wav_sintetico, referencia, None)
    segs = [e.datos for e in eventos if e.tipo == "segmento"]
    assert {s.rol.value for s in segs} == {"entrevistador", "entrevistado"}
    primera = next(s for s in segs if "buenos" in s.texto)
    assert primera.rol.value == "entrevistador"


def test_almacen_memoria_filtra_y_borra():
    emb, alm = EmbeddingsHash(), AlmacenMemoria()
    textos = ["experiencia en software", "vacaciones en la playa", "empresa de software en 2019"]
    alm.anadir(1, ["a", "b", "c"], textos, emb.embeber(textos))
    alm.anadir(2, ["x"], ["software"], emb.embeber(["software"]))
    r = alm.buscar(1, emb.embeber(["software"])[0], k=2)
    assert {x.id for x in r} == {"a", "c"}
    alm.borrar_entrevista(1)
    assert alm.buscar(1, emb.embeber(["software"])[0]) == []
    assert len(alm.buscar(2, emb.embeber(["software"])[0])) == 1


def test_mensajes_ida_y_vuelta():
    m = M.MensajeSegmento(id="s1", texto="hola", inicio=0.0, fin=1.0, rol="entrevistado", confirmado=False)
    assert M.desde_json(M.a_json(m)) == m
    s = M.MensajeSugerencia(id="q1", texto="¿Por qué dejó la empresa?", justificacion="mencionó el cambio")
    assert M.desde_json(M.a_json(s)).tipo == "sugerencia"


async def test_fuente_tiempo_real_dura_lo_que_el_audio(wav_sintetico):
    f = FuenteArchivo(wav_sintetico, tiempo_real=True, velocidad=12.0)  # 12 s de audio → 1 s de reloj
    t0 = time.perf_counter()
    n = sum([1 async for _ in f.bloques()])
    assert n == 120
    assert 0.95 <= time.perf_counter() - t0 <= 1.3
