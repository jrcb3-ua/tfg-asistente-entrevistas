"""Tarjeta 1.6: el esquema se crea, el borrado es en cascada y el almacén sqlite-vec cumple el puerto."""

from __future__ import annotations

from datetime import datetime

import numpy as np
import pytest
from sqlalchemy import func, inspect, select, text

from asistente.nucleo import puertos
from asistente.nucleo.fakes import EmbeddingsHash
from asistente.persistencia import esquema as E
from asistente.persistencia.bd import crear_esquema, crear_motor, fabrica_sesiones
from asistente.rag.almacen_sqlite_vec import AlmacenSqliteVec

TABLAS_ESPERADAS = {
    "entrevista",
    "participante",
    "documento",
    "fragmento",
    "tema",
    "segmento",
    "bloque",
    "sugerencia",
    "registro_log",
    "consentimiento",
    "elemento_vectorial",
    "meta",
    "vec_elementos",
}


@pytest.fixture
def motor(tmp_path):
    m = crear_motor(tmp_path / "app.db")
    crear_esquema(m, dimension=64)
    return m


def _entrevista_completa(sesion) -> int:
    e = E.Entrevista(titulo="Prueba", tipo="rrhh", fecha=datetime(2026, 12, 14))
    yo = E.Participante(rol="entrevistador", nombre="Jose")
    e.participantes += [yo, E.Participante(rol="entrevistado", nombre="Ana")]
    doc = E.Documento(tipo="cv", nombre_fichero="cv.pdf", texto="experiencia en software")
    doc.fragmentos.append(E.Fragmento(orden=0, texto="experiencia en software"))
    e.documentos.append(doc)
    bloque = E.Bloque(numero=1, inicio=0, fin=60, cerrado_por="tiempo", resumen="habló de su experiencia")
    e.bloques.append(bloque)
    e.temas.append(E.Tema(titulo="Trayectoria"))
    e.segmentos.append(E.Segmento(inicio=0, fin=3, texto="hola", hablante="A", rol="entrevistador"))
    e.sugerencias.append(E.Sugerencia(texto="¿Por qué cambió?", justificacion="mencionó X", origen="directo"))
    e.registros.append(E.RegistroLog(tipo="llm", datos={"tokens": 120}))
    e.consentimientos.append(E.Consentimiento(transcribir=True, texto_aceptado="Acepto", metodo="casilla"))
    sesion.add(e)
    sesion.commit()
    return e.id


def test_esquema_crea_todas_las_tablas(motor):
    assert TABLAS_ESPERADAS <= set(inspect(motor).get_table_names())
    with motor.connect() as con:
        assert con.execute(text("PRAGMA foreign_keys")).scalar() == 1
        assert con.execute(text("PRAGMA journal_mode")).scalar() == "wal"


def test_crear_esquema_es_idempotente_y_protege_la_dimension(motor):
    crear_esquema(motor, dimension=64)  # segunda vez: sin error
    with pytest.raises(ValueError, match="dimensión"):
        crear_esquema(motor, dimension=128)


def test_borrar_entrevista_borra_todo_en_cascada(motor):
    S = fabrica_sesiones(motor)
    with S() as s:
        eid = _entrevista_completa(s)
        otra = _entrevista_completa(s)
        s.delete(s.get(E.Entrevista, eid))
        s.commit()
        for modelo in (
            E.Participante,
            E.Documento,
            E.Tema,
            E.Segmento,
            E.Bloque,
            E.Sugerencia,
            E.RegistroLog,
            E.Consentimiento,
        ):
            assert s.scalar(select(func.count()).select_from(modelo).where(modelo.entrevista_id == eid)) == 0
        assert s.scalar(select(func.count()).select_from(E.Fragmento)) == 1  # solo el de la otra
        assert s.get(E.Entrevista, otra) is not None


def test_almacen_sqlite_vec_cumple_el_puerto(motor):
    emb = EmbeddingsHash(dimension=64)
    alm = AlmacenSqliteVec(motor)
    assert isinstance(alm, puertos.AlmacenVectorial)
    S = fabrica_sesiones(motor)
    with S() as s:
        e1, e2 = _entrevista_completa(s), _entrevista_completa(s)
    textos = ["experiencia en software", "vacaciones en la playa", "empresa de software en 2019"]
    alm.anadir(
        e1,
        ["fragmento:1", "fragmento:2", "bloque:1"],
        textos,
        emb.embeber(textos),
        [{"t": i} for i in range(3)],
    )
    alm.anadir(e2, ["fragmento:9"], ["software"], emb.embeber(["software"]))
    r = alm.buscar(e1, emb.embeber(["software"])[0], k=2)
    assert [x.id for x in r][0] in {"fragmento:1", "bloque:1"} and len(r) == 2
    assert r[0].distancia <= r[1].distancia
    assert "t" in r[0].metadatos
    alm.borrar_entrevista(e1)
    assert alm.buscar(e1, emb.embeber(["software"])[0]) == []
    assert alm.contar(e1) == 0 and alm.contar(e2) == 1


def test_almacen_rechaza_dimension_incorrecta(motor):
    with pytest.raises(ValueError):
        AlmacenSqliteVec(motor).anadir(1, ["a"], ["x"], np.zeros((1, 10), dtype=np.float32))
