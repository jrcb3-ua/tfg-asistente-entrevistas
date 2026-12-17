"""Conexión a SQLite con las opciones que exige el proyecto y creación del esquema."""

from __future__ import annotations

from pathlib import Path

import sqlite_vec
from sqlalchemy import Engine, create_engine, event, text
from sqlalchemy.orm import Session, sessionmaker

from .esquema import Base

DIMENSION_POR_DEFECTO = 384


def crear_motor(ruta: str | Path | None) -> Engine:
    """Motor SQLAlchemy sobre SQLite (`None` = en memoria) con sqlite-vec cargado.

    Cada conexión activa claves foráneas (necesarias para el borrado en cascada, RF-43),
    modo WAL (lecturas de la interfaz sin bloquear las escrituras del orquestador) y la
    extensión sqlite-vec (ADR-004).
    """
    url = "sqlite://" if ruta is None else f"sqlite:///{Path(ruta)}"
    if ruta is not None:
        Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    motor = create_engine(url)

    @event.listens_for(motor, "connect")
    def _al_conectar(dbapi_con, _registro):  # pragma: no cover - lo ejercitan todos los tests de BD
        dbapi_con.enable_load_extension(True)
        sqlite_vec.load(dbapi_con)
        dbapi_con.enable_load_extension(False)
        cur = dbapi_con.cursor()
        cur.execute("PRAGMA foreign_keys = ON")
        if ruta is not None:
            cur.execute("PRAGMA journal_mode = WAL")
        cur.close()

    return motor


def crear_esquema(motor: Engine, dimension: int = DIMENSION_POR_DEFECTO) -> None:
    """Crea (si no existen) las tablas relacionales y la tabla vectorial."""
    Base.metadata.create_all(motor)
    with motor.begin() as con:
        con.execute(text("CREATE TABLE IF NOT EXISTS meta (clave TEXT PRIMARY KEY, valor TEXT NOT NULL)"))
        fila = con.execute(text("SELECT valor FROM meta WHERE clave = 'dimension_vectores'")).fetchone()
        if fila is None:
            con.execute(text("INSERT INTO meta VALUES ('dimension_vectores', :d)"), {"d": str(dimension)})
        elif int(fila[0]) != dimension:
            raise ValueError(
                f"La base ya tiene vectores de dimensión {fila[0]} y se pide {dimension}: "
                "cambiar de modelo de embeddings exige reindexar."
            )
        con.execute(
            text(
                "CREATE VIRTUAL TABLE IF NOT EXISTS vec_elementos USING vec0("
                "id INTEGER PRIMARY KEY, entrevista_id INTEGER PARTITION KEY, "
                f"embedding float[{dimension}] distance_metric=cosine)"
            )
        )


def fabrica_sesiones(motor: Engine) -> sessionmaker[Session]:
    return sessionmaker(motor, expire_on_commit=False)
