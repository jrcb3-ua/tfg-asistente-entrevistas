"""Esquema relacional (SQLAlchemy 2, SQLite; ADR-003). Diagrama en `docs/tfg/MODELO_DATOS.md`.

Todas las tablas dependientes de una entrevista se borran en cascada con ella (RF-43).
Los vectores viven en la tabla virtual `vec_elementos` de sqlite-vec (ADR-004), enlazada
con `ElementoVectorial` por su `id`; su borrado lo gestiona `AlmacenSqliteVec`.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    LargeBinary,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


_CASCADA = "all, delete-orphan"


def _fk_entrevista() -> Mapped[int]:
    return mapped_column(ForeignKey("entrevista.id", ondelete="CASCADE"), index=True)


class Entrevista(Base):
    __tablename__ = "entrevista"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(200))
    tipo: Mapped[str] = mapped_column(String(30))  # periodistica | rrhh | investigacion | otra
    fecha: Mapped[datetime] = mapped_column(DateTime)
    idioma: Mapped[str] = mapped_column(String(10), default="es")
    estado: Mapped[str] = mapped_column(String(20), default="preparada")  # preparada | en_curso | finalizada
    resumen_final: Mapped[str | None] = mapped_column(Text)
    creada: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    participantes: Mapped[list[Participante]] = relationship(back_populates="entrevista", cascade=_CASCADA)
    documentos: Mapped[list[Documento]] = relationship(back_populates="entrevista", cascade=_CASCADA)
    temas: Mapped[list[Tema]] = relationship(back_populates="entrevista", cascade=_CASCADA)
    segmentos: Mapped[list[Segmento]] = relationship(back_populates="entrevista", cascade=_CASCADA)
    bloques: Mapped[list[Bloque]] = relationship(back_populates="entrevista", cascade=_CASCADA)
    sugerencias: Mapped[list[Sugerencia]] = relationship(back_populates="entrevista", cascade=_CASCADA)
    registros: Mapped[list[RegistroLog]] = relationship(back_populates="entrevista", cascade=_CASCADA)
    consentimientos: Mapped[list[Consentimiento]] = relationship(
        back_populates="entrevista", cascade=_CASCADA
    )


class Participante(Base):
    __tablename__ = "participante"

    id: Mapped[int] = mapped_column(primary_key=True)
    entrevista_id: Mapped[int] = _fk_entrevista()
    rol: Mapped[str] = mapped_column(String(20))  # entrevistador | entrevistado
    nombre: Mapped[str] = mapped_column(String(200))
    huella_voz: Mapped[bytes | None] = mapped_column(LargeBinary)  # embedding de voz (RF-04)

    entrevista: Mapped[Entrevista] = relationship(back_populates="participantes")


class Documento(Base):
    __tablename__ = "documento"

    id: Mapped[int] = mapped_column(primary_key=True)
    entrevista_id: Mapped[int] = _fk_entrevista()
    tipo: Mapped[str] = mapped_column(String(20))  # guion | biografia | cv | notas | otro
    nombre_fichero: Mapped[str] = mapped_column(String(300))
    texto: Mapped[str] = mapped_column(Text)
    subido: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    entrevista: Mapped[Entrevista] = relationship(back_populates="documentos")
    fragmentos: Mapped[list[Fragmento]] = relationship(back_populates="documento", cascade=_CASCADA)


class Fragmento(Base):
    """Trozo de un documento indexado en el RAG (RF-06)."""

    __tablename__ = "fragmento"

    id: Mapped[int] = mapped_column(primary_key=True)
    documento_id: Mapped[int] = mapped_column(ForeignKey("documento.id", ondelete="CASCADE"), index=True)
    orden: Mapped[int] = mapped_column(Integer)
    texto: Mapped[str] = mapped_column(Text)

    documento: Mapped[Documento] = relationship(back_populates="fragmentos")


class Tema(Base):
    """Tema del guion a cubrir (RF-07, RF-08, RF-22)."""

    __tablename__ = "tema"

    id: Mapped[int] = mapped_column(primary_key=True)
    entrevista_id: Mapped[int] = _fk_entrevista()
    titulo: Mapped[str] = mapped_column(String(300))
    descripcion: Mapped[str | None] = mapped_column(Text)
    origen: Mapped[str] = mapped_column(String(20), default="manual")  # guion | extraido | manual
    orden: Mapped[int] = mapped_column(Integer, default=0)
    estado: Mapped[str] = mapped_column(String(20), default="pendiente")  # pendiente | cubierto
    cubierto_en_bloque_id: Mapped[int | None] = mapped_column(ForeignKey("bloque.id", ondelete="SET NULL"))

    entrevista: Mapped[Entrevista] = relationship(back_populates="temas")


class Segmento(Base):
    """Fragmento de transcripción con hablante, tiempos y confianza (RF-13)."""

    __tablename__ = "segmento"

    id: Mapped[int] = mapped_column(primary_key=True)
    entrevista_id: Mapped[int] = _fk_entrevista()
    bloque_id: Mapped[int | None] = mapped_column(ForeignKey("bloque.id", ondelete="SET NULL"), index=True)
    inicio: Mapped[float] = mapped_column(Float)
    fin: Mapped[float] = mapped_column(Float)
    texto: Mapped[str] = mapped_column(Text)
    hablante: Mapped[str] = mapped_column(String(50))
    rol: Mapped[str] = mapped_column(String(20))
    confianza: Mapped[float] = mapped_column(Float, default=1.0)
    editado: Mapped[bool] = mapped_column(Boolean, default=False)  # RF-31

    entrevista: Mapped[Entrevista] = relationship(back_populates="segmentos")


class Bloque(Base):
    """Bloque conversacional con su resumen (RF-15, RF-16, RF-17)."""

    __tablename__ = "bloque"
    __table_args__ = (UniqueConstraint("entrevista_id", "numero"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    entrevista_id: Mapped[int] = _fk_entrevista()
    numero: Mapped[int] = mapped_column(Integer)
    inicio: Mapped[float] = mapped_column(Float)
    fin: Mapped[float] = mapped_column(Float)
    cerrado_por: Mapped[str] = mapped_column(String(30))  # tiempo | turnos | cambio_tema | fin
    resumen: Mapped[str | None] = mapped_column(Text)
    resumen_global: Mapped[str | None] = mapped_column(Text)  # resumen acumulado tras este bloque
    afirmaciones_no_respaldadas: Mapped[list | None] = mapped_column(JSON)  # RF-24

    entrevista: Mapped[Entrevista] = relationship(back_populates="bloques")


class Sugerencia(Base):
    """Pregunta a priori o sugerida en directo, con justificación trazable (RF-19 a RF-23, RF-27)."""

    __tablename__ = "sugerencia"

    id: Mapped[int] = mapped_column(primary_key=True)
    entrevista_id: Mapped[int] = _fk_entrevista()
    bloque_id: Mapped[int | None] = mapped_column(ForeignKey("bloque.id", ondelete="SET NULL"))
    tema_id: Mapped[int | None] = mapped_column(ForeignKey("tema.id", ondelete="SET NULL"))
    texto: Mapped[str] = mapped_column(Text)
    justificacion: Mapped[str] = mapped_column(Text, default="")
    fuentes: Mapped[list] = mapped_column(JSON, default=list)  # ids de segmentos / fragmentos citados
    origen: Mapped[str] = mapped_column(String(20))  # a_priori | directo
    estado: Mapped[str] = mapped_column(String(20), default="propuesta")
    # propuesta | mostrada | fijada | usada | descartada | filtrada (repetida o ya respondida)
    creada: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    actualizada: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    entrevista: Mapped[Entrevista] = relationship(back_populates="sugerencias")


class RegistroLog(Base):
    """Log auditable: llamadas al LLM (tokens, coste, tiempo), cambios de estado de sugerencias, avisos."""

    __tablename__ = "registro_log"

    id: Mapped[int] = mapped_column(primary_key=True)
    entrevista_id: Mapped[int] = _fk_entrevista()
    instante: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    tipo: Mapped[str] = mapped_column(String(40))
    datos: Mapped[dict] = mapped_column(JSON, default=dict)

    entrevista: Mapped[Entrevista] = relationship(back_populates="registros")


class Consentimiento(Base):
    """Registro de consentimiento exigido antes de iniciar la sesión (RF-41, RF-14)."""

    __tablename__ = "consentimiento"

    id: Mapped[int] = mapped_column(primary_key=True)
    entrevista_id: Mapped[int] = _fk_entrevista()
    participante_id: Mapped[int | None] = mapped_column(ForeignKey("participante.id", ondelete="SET NULL"))
    transcribir: Mapped[bool] = mapped_column(Boolean)
    grabar_audio: Mapped[bool] = mapped_column(Boolean, default=False)
    texto_aceptado: Mapped[str] = mapped_column(Text)
    metodo: Mapped[str] = mapped_column(String(30))  # verbal_grabado | escrito | casilla
    fecha: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    entrevista: Mapped[Entrevista] = relationship(back_populates="consentimientos")


class ElementoVectorial(Base):
    """Texto indexado en el RAG; su vector está en `vec_elementos` con el mismo id (ADR-004)."""

    __tablename__ = "elemento_vectorial"

    id: Mapped[int] = mapped_column(primary_key=True)
    entrevista_id: Mapped[int] = _fk_entrevista()
    clave: Mapped[str] = mapped_column(String(80))  # p. ej. "fragmento:12" o "bloque:3"
    texto: Mapped[str] = mapped_column(Text)
    metadatos: Mapped[dict] = mapped_column(JSON, default=dict)

    __table_args__ = (UniqueConstraint("entrevista_id", "clave"),)


TABLAS = [t.name for t in Base.metadata.sorted_tables]
