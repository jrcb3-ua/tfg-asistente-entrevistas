"""Adaptador del puerto `AlmacenVectorial` sobre sqlite-vec (ADR-004).

Los textos y metadatos están en `elemento_vectorial` y los vectores en la tabla virtual
`vec_elementos`, ambos en el mismo fichero SQLite: el borrado de una entrevista es una
única transacción (RF-43).
"""

from __future__ import annotations

import json

import numpy as np
from sqlalchemy import Engine, delete, func, select, text

from ..nucleo.modelos import ResultadoBusqueda
from ..persistencia.esquema import ElementoVectorial


class AlmacenSqliteVec:
    def __init__(self, motor: Engine):
        self._motor = motor
        with motor.connect() as con:
            self.dimension = int(
                con.execute(text("SELECT valor FROM meta WHERE clave='dimension_vectores'")).scalar()
            )

    def anadir(self, entrevista_id, ids, textos, vectores, metadatos=None) -> None:
        vectores = np.asarray(vectores, dtype=np.float32)
        if vectores.ndim != 2 or vectores.shape[1] != self.dimension:
            raise ValueError(f"se esperaban vectores de dimensión {self.dimension}, llegan {vectores.shape}")
        metadatos = metadatos or [{} for _ in ids]
        with self._motor.begin() as con:
            for clave, texto, vec, md in zip(ids, textos, vectores, metadatos, strict=True):
                fila_id = con.execute(
                    ElementoVectorial.__table__.insert().values(
                        entrevista_id=entrevista_id, clave=clave, texto=texto, metadatos=md
                    )
                ).inserted_primary_key[0]
                con.execute(
                    text("INSERT INTO vec_elementos(id, entrevista_id, embedding) VALUES (:i, :e, :v)"),
                    {"i": fila_id, "e": entrevista_id, "v": vec.tobytes()},
                )

    def buscar(self, entrevista_id, vector, k=5) -> list[ResultadoBusqueda]:
        q = np.asarray(vector, dtype=np.float32).reshape(-1)
        with self._motor.connect() as con:
            filas = con.execute(
                text(
                    "SELECT v.id, v.distance, e.clave, e.texto, e.metadatos FROM vec_elementos v "
                    "JOIN elemento_vectorial e ON e.id = v.id "
                    "WHERE v.embedding MATCH :q AND k = :k AND v.entrevista_id = :e ORDER BY v.distance"
                ),
                {"q": q.tobytes(), "k": k, "e": entrevista_id},
            ).fetchall()
        return [
            ResultadoBusqueda(f.clave, f.texto, float(f.distance), json.loads(f.metadatos)) for f in filas
        ]

    def borrar_entrevista(self, entrevista_id) -> None:
        with self._motor.begin() as con:
            con.execute(text("DELETE FROM vec_elementos WHERE entrevista_id = :e"), {"e": entrevista_id})
            con.execute(delete(ElementoVectorial).where(ElementoVectorial.entrevista_id == entrevista_id))

    def contar(self, entrevista_id: int) -> int:
        with self._motor.connect() as con:
            return con.execute(
                select(func.count()).where(ElementoVectorial.entrevista_id == entrevista_id)
            ).scalar_one()
