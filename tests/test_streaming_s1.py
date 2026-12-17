"""Tests de la lógica de los candidatos de las tarjetas 1.1 y 1.2 sin modelos reales.

Los transcriptores y extractores falsos se basan en una «partitura» sintética: se sabe qué
palabra suena en cada instante y qué hablante habla, de modo que se puede comprobar la
política LocalAgreement, la segmentación por VAD, la diarización en línea, el reloj simulado
y la ganancia automática.
"""

from __future__ import annotations

import time

import numpy as np
import pytest

from asistente.asr.local_agreement import WhisperLocalAgreement
from asistente.asr.vad_enunciados import WhisperPorEnunciados
from asistente.audio.ganancia import GananciaAutomatica
from asistente.diarizacion.en_linea import DiarizadorAgrupamiento, DiarizadorHuella
from asistente.evaluacion.cronometro import ASRCronometrado
from asistente.nucleo.modelos import FRECUENCIA_MUESTREO as SR
from asistente.nucleo.modelos import BloqueAudio, Palabra, Rol

# Partitura: (palabra, inicio, fin, hablante). Silencio entre 4.0 y 5.0 s.
PARTITURA = [
    ("hola", 0.2, 0.6, "A"),
    ("buenos", 0.7, 1.1, "A"),
    ("dias", 1.2, 1.6, "A"),
    ("cuentame", 1.8, 2.4, "A"),
    ("tu", 2.5, 2.7, "A"),
    ("experiencia", 2.8, 3.6, "A"),
    ("pues", 5.0, 5.3, "B"),
    ("trabaje", 5.4, 5.9, "B"),
    ("diez", 6.0, 6.3, "B"),
    ("años", 6.4, 6.8, "B"),
    ("en", 6.9, 7.0, "B"),
    ("sevilla", 7.1, 7.7, "B"),
    ("y", 7.8, 7.9, "B"),
    ("luego", 8.0, 8.4, "B"),
    ("madrid", 8.5, 9.0, "B"),
]
DURACION = 10.0


def _audio() -> np.ndarray:
    """Audio sintético: tono distinto por hablante donde hay palabra, ruido muy bajo en el resto."""
    t = np.arange(int(DURACION * SR)) / SR
    x = np.random.default_rng(0).normal(0, 1e-4, t.size).astype(np.float32)
    for _, a, b, h in PARTITURA:
        m = (t >= a) & (t < b)
        x[m] = 0.3 * np.sin(2 * np.pi * (200 if h == "A" else 330) * t[m])
    return x


def _bloques(x, tam=0.1):
    n = int(tam * SR)
    return [BloqueAudio(x[i : i + n], i / SR) for i in range(0, len(x), n)]


class TranscriptorFalso:
    """Devuelve las palabras de la partitura contenidas en el audio recibido.

    Para ubicarse usa un «reloj» externo (offset absoluto del audio que recibe), que el test
    actualiza; la última palabra cortada por el final del audio se devuelve mal escrita para
    simular la inestabilidad de Whisper en el borde.
    """

    def __init__(self):
        self.offset = 0.0
        self.llamadas = 0

    def __call__(self, audio, contexto=""):
        self.llamadas += 1
        fin = self.offset + len(audio) / SR
        out = []
        for w, a, b, _ in PARTITURA:
            if a >= self.offset - 0.01 and a < fin:
                texto = w if b <= fin else w[: max(1, len(w) // 2)] + "-"
                out.append(Palabra(texto, a - self.offset, min(b, fin) - self.offset))
        return out


def _con_offset(motor, transcriptor, atributo="_inicio_bufer"):
    original = transcriptor.__call__

    def llamar(audio, contexto=""):
        transcriptor.offset = getattr(motor, atributo)
        return original(audio, contexto)

    motor._t = llamar
    return motor


def test_local_agreement_confirma_solo_lo_estable_y_no_repite():
    tr = TranscriptorFalso()
    motor = _con_offset(WhisperLocalAgreement(tr, paso_s=1.0, max_bufer_s=4.0), tr)
    eventos = []
    for b in _bloques(_audio()):
        eventos += motor.procesar(b)
    eventos += motor.finalizar()
    confirmadas = [p.texto for e in eventos if e.confirmado for p in e.palabras]
    assert confirmadas == [w for w, *_ in PARTITURA]  # todas, en orden, sin duplicar ni truncar
    assert any(not e.confirmado for e in eventos)  # hubo texto parcial
    # Ninguna palabra confirmada antes de que haya sonado entera.
    assert all(not p.texto.endswith("-") for e in eventos if e.confirmado for p in e.palabras)


def test_local_agreement_recorta_el_bufer():
    tr = TranscriptorFalso()
    motor = _con_offset(WhisperLocalAgreement(tr, paso_s=1.0, max_bufer_s=4.0), tr)
    for b in _bloques(_audio()):
        motor.procesar(b)
        assert len(motor._bufer) / SR <= 4.0 + 1.0 + 1e-6


def test_vad_por_enunciados_emite_al_detectar_silencio():
    def vad(audio):  # voz donde hay energía, agrupando huecos < 0.15 s
        e = np.abs(audio) > 0.01
        tramos, ini = [], None
        for i in range(0, len(e), 160):
            v = e[i : i + 160].any()
            t = i / SR
            if v and ini is None:
                ini = t
            if not v and ini is not None:
                tramos.append([ini, t])
                ini = None
        if ini is not None:
            tramos.append([ini, len(audio) / SR])
        fus = []
        for a, b in tramos:
            if fus and a - fus[-1][1] < 0.15:
                fus[-1][1] = b
            else:
                fus.append([a, b])
        return [tuple(x) for x in fus]

    tr = TranscriptorFalso()
    motor = WhisperPorEnunciados(tr, vad, paso_s=0.5, silencio_s=0.6, margen_s=0.0)
    motor = _con_offset(motor, tr)
    tr2 = motor._t
    motor._t = lambda audio, ctx="": (
        setattr(tr, "offset", motor._inicio_bufer + motor._a_actual),
        tr(audio, ctx),
    )[1]
    original_emitir = motor._emitir

    def emitir(ini, fin):
        motor._a_actual = max(0.0, ini - motor._margen)
        return original_emitir(ini, fin)

    motor._emitir = emitir
    del tr2
    salida = []
    for b in _bloques(_audio()):
        evs = motor.procesar(b)
        salida += [(b.fin, e) for e in evs]
    salida += [(DURACION, e) for e in motor.finalizar()]
    textos = [" ".join(p.texto for p in e.palabras) for _, e in salida]
    assert textos[0] == "hola buenos dias cuentame tu experiencia"
    assert " ".join(textos) == " ".join(w for w, *_ in PARTITURA)
    # El primer enunciado sale tras ≥ 0.6 s de silencio y antes de que empiece el segundo.
    assert 3.6 + 0.6 <= salida[0][0] <= 5.0


class ExtractorFalso:
    """Embedding = espectro grueso: separa los dos tonos de la partitura."""

    def __call__(self, audio):
        n = max(len(audio), SR)
        f = np.abs(np.fft.rfft(audio, n=n))[150 * n // SR : 400 * n // SR]
        k = len(f) * 100 // 250
        return np.array([f[:k].sum(), f[k:].sum(), 1e-3])


def _vad_energia(audio):
    e = np.abs(audio) > 0.01
    if not e.any():
        return []
    idx = np.flatnonzero(e)
    return [(idx[0] / SR, (idx[-1] + 1) / SR)]


def _diarizar(d):
    turnos = []
    for b in _bloques(_audio()):
        turnos += d.procesar(b)
    return turnos + d.finalizar()


def test_diarizador_huella_separa_roles():
    d = DiarizadorHuella(ExtractorFalso(), _vad_energia, umbral=0.5)
    x = _audio()
    d.registrar_huella(x[int(0.2 * SR) : int(3.6 * SR)])  # voz de A = entrevistador
    turnos = _diarizar(d)
    assert turnos
    for t in turnos:
        medio = (t.inicio + t.fin) / 2
        esperado = Rol.ENTREVISTADOR if medio < 4.5 else Rol.ENTREVISTADO
        assert t.rol == esperado, t
    assert all(b.inicio >= a.fin - 1e-6 for a, b in zip(turnos, turnos[1:]))  # sin solapes


def test_diarizador_agrupamiento_encuentra_dos_hablantes():
    d = DiarizadorAgrupamiento(ExtractorFalso(), _vad_energia, umbral_nuevo=0.5)
    turnos = _diarizar(d)
    antes = {t.hablante for t in turnos if t.fin < 3.6}
    despues = {t.hablante for t in turnos if t.inicio > 5.5}
    assert len(antes) == 1 and len(despues) == 1 and antes != despues
    # Regla causal «habla menos = entrevistador»: cada turno se etiqueta con lo oído hasta entonces.
    assert turnos[0].rol == Rol.DESCONOCIDO  # aún solo hay un hablante
    assert turnos[-1].rol in (Rol.ENTREVISTADOR, Rol.ENTREVISTADO)
    tiempo = d._tiempo
    menos = min(tiempo, key=tiempo.get)
    assert turnos[-1].rol == (Rol.ENTREVISTADOR if turnos[-1].hablante == menos else Rol.ENTREVISTADO)


def test_huella_es_obligatoria():
    d = DiarizadorHuella(ExtractorFalso(), _vad_energia)
    with pytest.raises(RuntimeError):
        _diarizar(d)


def test_reloj_simulado_acumula_computo():
    class Lento:
        nombre = "lento"

        def procesar(self, b):
            time.sleep(0.05)
            from asistente.nucleo.modelos import EventoASR

            return [EventoASR("x", b.inicio, b.fin, True)]

        def finalizar(self):
            return []

    c = ASRCronometrado(Lento(), duracion=1.0)
    for i in range(10):  # 10 bloques de 0.1 s pero cada uno tarda 0.05 s: el motor no se retrasa
        c.procesar(BloqueAudio(np.zeros(1600, dtype=np.float32), i * 0.1))
    lat = c.latencias(True)
    assert len(lat) == 10 and all(0.04 < x < 0.2 for x in lat)

    class MuyLento(Lento):
        def procesar(self, b):
            time.sleep(0.15)
            return super().procesar(b)

    c = ASRCronometrado(MuyLento(), duracion=1.0)
    for i in range(10):  # cada bloque tarda más de lo que dura: la latencia crece (cola)
        c.procesar(BloqueAudio(np.zeros(1600, dtype=np.float32), i * 0.1))
    lat = c.latencias(True)
    assert lat[-1] > lat[0] + 0.5


def test_ganancia_automatica_iguala_niveles():
    agc = GananciaAutomatica(objetivo_dbfs=-23.0)
    t = np.arange(SR) / SR
    flojo = (0.0141 * np.sin(2 * np.pi * 220 * t)).astype(np.float32)  # ≈ −40 dBFS
    salida = [agc(b) for b in _bloques(np.tile(flojo, 5))]
    rms = np.sqrt(np.mean(np.concatenate([b.muestras for b in salida[-10:]]) ** 2))
    assert -30 < 20 * np.log10(rms) < -15
    silencio = agc(BloqueAudio(np.zeros(1600, dtype=np.float32), 0.0))
    assert np.all(silencio.muestras == 0)


def test_local_agreement_no_da_como_contexto_lo_que_sigue_en_el_bufer():
    tr = TranscriptorFalso()
    contextos = []
    motor = WhisperLocalAgreement(tr, paso_s=1.0, max_bufer_s=4.0)

    def llamar(audio, contexto=""):
        contextos.append((motor._inicio_bufer, contexto))
        tr.offset = motor._inicio_bufer
        return tr(audio, contexto)

    motor._t = llamar
    for b in _bloques(_audio()):
        motor.procesar(b)
    for inicio, ctx in contextos:
        dentro = {w for w, a, b, _ in PARTITURA if a >= inicio and b <= inicio + 4}
        fuera = {w for w, a, b, _ in PARTITURA if b <= inicio}
        assert not (set(ctx.split()) & (dentro - fuera)), (inicio, ctx)
    assert any(c for _, c in contextos)  # tras recortar el búfer sí hay contexto
