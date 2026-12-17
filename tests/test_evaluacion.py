"""Tarjeta 1.3: métricas, formato de referencias, fuente repetible y banco de evaluación de extremo a extremo."""

from __future__ import annotations

import asyncio
import hashlib
import json

import pytest

from asistente import cli
from asistente.audio.fuente_archivo import FuenteArchivo
from asistente.evaluacion import metricas
from asistente.evaluacion import referencias as R
from asistente.evaluacion.banco import ConfigEvaluacion, ejecutar
from asistente.evaluacion.normalizacion import normalizar
from asistente.nucleo.modelos import Rol, TurnoHablante

from .conftest import FRASES

# ---------- normalización y WER ----------


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("¿Y después, qué hizo?", "y después qué hizo"),
        ("En 2019 cambié de empresa.", "en dos mil diecinueve cambié de empresa"),
        ("Un 20 % más, eh, o sea", "un veinte por ciento más o sea"),
        ("Cuesta 1.500 euros y mide 3,5 metros", "cuesta mil quinientos euros y mide tres coma cinco metros"),
        ("Bueno {risas} mm vale {inaudible}", "bueno vale"),
        ("auto-empleo «real»", "auto empleo real"),
    ],
)
def test_normalizacion(entrada, esperado):
    assert normalizar(entrada) == esperado


def test_wer_caso_conocido():
    r = metricas.wer("uno dos tres cuatro", "uno X tres")  # 1 sustitución + 1 borrado sobre 4 palabras
    assert r["wer"] == pytest.approx(0.5)
    assert (r["sustituciones"], r["borrados"], r["inserciones"]) == (1, 1, 0)


def test_wer_ignora_formato():
    assert metricas.wer("En 2019, ¿vale?", "en dos mil diecinueve vale")["wer"] == 0.0


# ---------- DER y acierto de rol ----------


def _t(h, a, b, rol=Rol.DESCONOCIDO):
    return TurnoHablante(h, a, b, rol)


def test_der_caso_conocido():
    ref = [_t("A", 0, 10), _t("B", 10, 20)]
    hip = [_t("x", 0, 10), _t("y", 10, 15), _t("x", 15, 20)]  # 5 s de 20 con el hablante equivocado
    r = metricas.der(ref, hip, collar=0.0)
    assert r["der"] == pytest.approx(0.25)
    assert r["confusion"] == pytest.approx(0.25)
    assert r["voz_no_detectada"] == 0 and r["falsa_alarma"] == 0


def test_der_perfecto_con_etiquetas_distintas():
    ref = [_t("ENTREVISTADOR", 0, 4), _t("ENTREVISTADO", 4, 10)]
    hip = [_t("SPEAKER_01", 0, 4), _t("SPEAKER_00", 4, 10)]
    assert metricas.der(ref, hip)["der"] == pytest.approx(0.0)


def test_acierto_rol():
    ref = [_t("ENTREVISTADOR", 0, 4), _t("ENTREVISTADO", 4, 10)]
    bien = [_t("s1", 0, 4, Rol.ENTREVISTADOR), _t("s2", 4, 10, Rol.ENTREVISTADO)]
    cruzado = [_t("s1", 0, 4, Rol.ENTREVISTADO), _t("s2", 4, 10, Rol.ENTREVISTADOR)]
    assert metricas.acierto_rol(ref, bien) == pytest.approx(1.0, abs=0.01)
    assert metricas.acierto_rol(ref, cruzado) == pytest.approx(0.0, abs=0.01)
    assert metricas.der(ref, cruzado)["der"] == pytest.approx(0.0)  # el DER no ve el cruce de roles


# ---------- formato de referencias ----------


def test_referencia_valida(tmp_path):
    f = tmp_path / "E99_referencia.txt"
    f.write_text(
        "# comentario\n[00:00.0 - 00:02.5] ENTREVISTADOR: Hola.\n\n[00:02.8 - 01:05.0] ENTREVISTADO: Qué tal {risas}\n"
    )
    turnos = R.leer(f)
    assert [(t.rol, t.inicio, t.fin) for t in turnos] == [
        ("ENTREVISTADOR", 0.0, 2.5),
        ("ENTREVISTADO", 2.8, 65.0),
    ]
    assert R.a_rttm(turnos, "E99").splitlines()[1].split()[3:5] == ["2.800", "62.200"]


def test_referencia_detecta_errores(tmp_path):
    f = tmp_path / "mal.txt"
    f.write_text(
        "[00:05.0 - 00:04.0] ENTREVISTADOR: al revés\n[00:01.0 - 00:02.0] JEFE: rol raro\nlínea sin formato\n"
    )
    with pytest.raises(R.ErrorFormato) as e:
        R.leer(f)
    msg = str(e.value)
    assert "línea 1" in msg and "JEFE" in msg and "línea 3" in msg and "orden temporal" in msg


def test_escribir_y_leer_es_estable(tmp_path):
    turnos = [R.Turno(0.0, 2.5, "ENTREVISTADOR", "Hola"), R.Turno(62.8, 3725.4, "ENTREVISTADO", "Largo")]
    R.escribir(tmp_path / "x.txt", turnos, cabecera="borrador")
    assert [(t.inicio, t.fin, t.rol, t.texto) for t in R.leer(tmp_path / "x.txt")] == [
        (t.inicio, t.fin, t.rol, t.texto) for t in turnos
    ]


# ---------- fuente repetible ----------


def _huella(fuente) -> str:
    async def leer():
        h = hashlib.sha256()
        async for b in fuente.bloques():
            h.update(b.muestras.tobytes())
            h.update(str(b.inicio).encode())
        return h.hexdigest()

    return asyncio.run(leer())


def test_fuente_archivo_es_repetible(wav_sintetico):
    """Criterio de aceptación de 1.3: el mismo audio produce el mismo flujo de entrada."""
    a = _huella(FuenteArchivo(wav_sintetico, tiempo_real=False))
    b = _huella(FuenteArchivo(wav_sintetico, tiempo_real=False))
    c = _huella(FuenteArchivo(wav_sintetico, tiempo_real=True, velocidad=50))
    assert a == b == c


def test_fuente_rechaza_frecuencia_incorrecta(tmp_path):
    import numpy as np
    import soundfile as sf

    sf.write(tmp_path / "x.wav", np.zeros(4410, dtype=np.float32), 44100)
    with pytest.raises(ValueError, match="16 kHz"):
        FuenteArchivo(tmp_path / "x.wav")


# ---------- banco de extremo a extremo ----------


@pytest.fixture
def datos(tmp_path, wav_sintetico):
    (tmp_path / "audio").mkdir()
    (tmp_path / "referencias").mkdir()
    wav_sintetico.rename(tmp_path / "audio" / "E99_sintetico.wav")
    turnos = []
    for h, t0, frase in FRASES:
        n = len(frase.split())
        turnos.append(R.Turno(t0, t0 + 0.5 * n - 0.1, "ENTREVISTADOR" if h == "A" else "ENTREVISTADO", frase))
    R.escribir(tmp_path / "referencias" / "E99_referencia.txt", turnos)
    return tmp_path


def test_banco_con_oraculos_da_metricas_perfectas(datos, tmp_path):
    cfg = ConfigEvaluacion(
        fragmentos=["E99"],
        tiempo_real=True,
        velocidad=4.0,
        dir_audio=str(datos / "audio"),
        dir_referencias=str(datos / "referencias"),
        opciones={"retraso_oraculo": 0.5},
    )
    carpeta = ejecutar(cfg, tmp_path / "informes")
    inf = json.loads((carpeta / "informe.json").read_text())
    frag = inf["fragmentos"][0]
    assert frag["wer"]["wer"] == 0.0
    assert frag["der"]["der"] < 0.02
    assert frag["acierto_rol"] > 0.98
    # Retraso del oráculo 0,5 s de audio = 0,125 s de reloj a ×4 (+ como mucho un bloque de 100 ms / 4).
    assert 0.10 <= frag["latencia_confirmado"]["media_s"] <= 0.20
    assert inf["equipo"]["python"]
    assert "hipotesis" not in frag  # el texto transcrito no va al informe del repositorio (RNF-12)
    privado = datos / "evaluaciones" / carpeta.name / "E99_hipotesis.txt"
    assert "buenos días" in privado.read_text()
    assert "WER global" in (carpeta / "informe.md").read_text()


def test_cli_evaluar_y_validar(datos, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "DATOS", datos)
    assert cli.main(["referencias", "validar", "E99"]) == 0
    assert (datos / "referencias" / "E99.rttm").exists()
    salida = tmp_path / "inf"
    assert cli.main(["evaluar", "E99", "--acelerado", "--limite", "6", "--salida", str(salida)]) == 0
    assert "WER global" in capsys.readouterr().out
    assert cli.main(["referencias", "validar", "E00"]) == 1  # no existe


# ---------- zonas EXCLUIR (tramos con voz no anotable) ----------


def test_excluir_se_lee_y_no_cuenta(tmp_path):
    f = tmp_path / "E97_referencia.txt"
    f.write_text(
        "[00:00.0 - 00:02.0] ENTREVISTADOR: hola qué tal\n"
        "[00:02.0 - 00:10.0] EXCLUIR: entrevistador casi inaudible\n"
        "[00:10.0 - 00:12.0] ENTREVISTADO: muy bien\n"
    )
    t = R.leer(f)
    assert R.texto_completo(t) == "hola qué tal muy bien"
    assert R.zonas_excluidas(t) == [(2.0, 10.0)]
    assert [x.hablante for x in R.a_turnos_hablante(t)] == ["ENTREVISTADOR", "ENTREVISTADO"]
    assert "EXCLUIR" not in R.a_rttm(t, "E97")
    assert R.a_uem(t, "E97", 15.0) == "E97 1 0.000 2.000\nE97 1 10.000 15.000\n"


def test_der_ignora_zonas_excluidas():
    ref = [_t("A", 0, 10), _t("B", 20, 30)]
    hip = [_t("x", 0, 10), _t("y", 10, 20), _t("z", 20, 30)]  # 10-20 s: voz que la referencia no anotó
    assert metricas.der(ref, hip, collar=0.0)["falsa_alarma"] > 0
    assert metricas.der(ref, hip, collar=0.0, excluir=[(10, 20)])["der"] == pytest.approx(0.0)


def test_hipotesis_sin_palabras_en_zonas_excluidas():
    from asistente.evaluacion.banco import texto_hipotesis
    from asistente.nucleo.modelos import EventoASR, Palabra

    ws = [Palabra("hola", 0, 1), Palabra("ruido", 3, 4), Palabra("adiós", 11, 12)]
    ev = EventoASR("hola ruido adiós", 0, 12, True, tuple(ws))
    assert texto_hipotesis([ev], [(2.0, 10.0)]) == "hola adiós"


def test_banco_simulado_reconstruye_la_latencia_sin_esperar(datos, tmp_path):
    """Modo de las tarjetas 1.1/1.2: audio sin esperas y latencia = retraso del motor + cómputo."""
    cfg = ConfigEvaluacion(
        fragmentos=["E99"],
        tiempo_real=False,
        dir_audio=str(datos / "audio"),
        dir_referencias=str(datos / "referencias"),
        opciones={"retraso_oraculo": 0.5},
    )
    carpeta = ejecutar(cfg, tmp_path / "informes")
    inf = json.loads((carpeta / "informe.json").read_text())
    frag = inf["fragmentos"][0]
    assert frag["modo_latencia"] == "simulada con cómputo"
    assert frag["segundos_reloj"] < frag["duracion_s"] / 4
    assert frag["wer"]["wer"] == 0.0 and frag["der"]["der"] < 0.02
    assert 0.4 <= frag["latencia_confirmado"]["media_s"] <= 0.75
    assert frag["latencia_diarizador"]["n"] > 0
    assert inf["agregado"]["rtf_computo_asr_medio"] < 0.1


def test_banco_solo_diarizacion(datos, tmp_path):
    cfg = ConfigEvaluacion(
        fragmentos=["E99"],
        asr="ninguno",
        tiempo_real=False,
        dir_audio=str(datos / "audio"),
        dir_referencias=str(datos / "referencias"),
    )
    inf = json.loads((ejecutar(cfg, tmp_path / "informes") / "informe.json").read_text())
    assert inf["fragmentos"][0]["wer"] is None and inf["agregado"]["wer_global"] is None
    assert inf["fragmentos"][0]["der"]["der"] < 0.02
