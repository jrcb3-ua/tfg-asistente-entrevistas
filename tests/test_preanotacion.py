"""Tarjeta 1.7: lógica de la pre-anotación (sin modelos) y bloqueo de referencias sin revisar."""

from __future__ import annotations

import pytest

from asistente import cli
from asistente.evaluacion import referencias as R
from asistente.evaluacion.banco import localizar_referencia
from asistente.evaluacion.preanotacion import (
    MARCA_SIN_REVISAR,
    PalabraH,
    a_turnos,
    agrupar_lineas,
    asignar_hablantes,
    asignar_roles,
    suavizar,
)


def _palabras(textos_y_tiempos):
    return [PalabraH(t, a, b, 0.9) for t, a, b in textos_y_tiempos]


def test_asigna_por_solape_y_por_cercania():
    ps = _palabras([(" hola", 0.0, 0.4), (" qué", 1.0, 1.3), (" tal", 5.0, 5.2)])
    asignar_hablantes(ps, [("S0", 0.0, 0.5), ("S1", 0.9, 2.0)])
    assert [p.hablante for p in ps] == ["S0", "S1", "S1"]  # la última no solapa: turno más cercano


def test_suaviza_islas_cortas_pero_no_turnos_reales():
    ps = _palabras([(f" w{i}", i * 0.3, i * 0.3 + 0.25) for i in range(12)])
    etiquetas = ["A"] * 5 + ["B"] + ["A"] * 6  # isla de 1 palabra → A
    for p, h in zip(ps, etiquetas, strict=True):
        p.hablante = h
    assert {p.hablante for p in suavizar(ps)} == {"A"}
    etiquetas = ["A"] * 4 + ["B"] * 5 + ["A"] * 3  # turno real de 5 palabras → se mantiene
    for p, h in zip(ps, etiquetas, strict=True):
        p.hablante = h
    assert [p.hablante for p in suavizar(ps)] == etiquetas


def test_agrupa_por_hablante_y_corta_en_pausas_largas():
    ps = _palabras([(" ¿Qué", 0, 0.3), (" tal?", 0.3, 0.6), (" Bien.", 1.0, 1.4), (" Luego", 5.0, 5.4)])
    for p, h in zip(ps, ["A", "A", "B", "B"], strict=True):
        p.hablante = h
    lineas = agrupar_lineas(ps)
    assert [(h, t) for h, _, _, t in lineas] == [("A", "¿Qué tal?"), ("B", "Bien."), ("B", "Luego")]


def test_roles_por_tiempo_de_habla_y_formato_valido(tmp_path):
    lineas = [
        ("S0", 0, 2, "¿Cómo empezó?"),
        ("S1", 2, 30, "Empecé en 2010 en una empresa."),
        ("S0", 30, 32, "¿Y después?"),
        ("S1", 32, 60, "Cambié."),
    ]
    roles = asignar_roles(lineas)
    assert roles == {"S0": "ENTREVISTADOR", "S1": "ENTREVISTADO"}
    # Un invitado que hace preguntas retóricas no se convierte en entrevistador (caso E01/E02).
    retoricas = [("S0", 0, 5, "¿Qué opina?"), ("S1", 5, 60, "¿Y qué hacemos? ¿Y quién paga? ¿Y entonces?")]
    assert asignar_roles(retoricas) == {"S0": "ENTREVISTADOR", "S1": "ENTREVISTADO"}
    # Un tercer hablante minoritario queda como OTRO.
    assert asignar_roles([*lineas, ("S2", 60, 61, "Hola")])["S2"] == "OTRO"
    R.escribir(tmp_path / "x.txt", a_turnos(lineas, roles))
    assert len(R.leer(tmp_path / "x.txt")) == 4


def test_referencia_sin_revisar_no_se_puede_evaluar(tmp_path, monkeypatch, capsys):
    ref = tmp_path / "referencias" / "E98_referencia.txt"
    ref.parent.mkdir()
    R.escribir(ref, [R.Turno(0, 1, "ENTREVISTADOR", "Hola")], cabecera=MARCA_SIN_REVISAR)
    with pytest.raises(ValueError, match="SIN REVISAR"):
        localizar_referencia(tmp_path / "referencias", "E98")
    monkeypatch.setattr(cli, "DATOS", tmp_path)
    assert cli.main(["referencias", "validar", "E98"]) == 1
    assert "SIN REVISAR" in capsys.readouterr().out
    # Al borrar la marca, ya es válida.
    ref.write_text("\n".join(x for x in ref.read_text().splitlines() if "SIN REVISAR" not in x))
    assert cli.main(["referencias", "validar", "E98"]) == 0
