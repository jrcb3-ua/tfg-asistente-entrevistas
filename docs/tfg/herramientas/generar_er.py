"""Genera el diagrama entidad-relación (Mermaid) a partir del esquema de SQLAlchemy.

Uso: uv run python docs/tfg/herramientas/generar_er.py > docs/tfg/MODELO_DATOS_er.mmd
"""

from asistente.persistencia.esquema import Base

TIPOS = {"INTEGER": "int", "VARCHAR": "string", "TEXT": "text", "DATETIME": "datetime",
         "FLOAT": "float", "BOOLEAN": "bool", "BLOB": "blob", "JSON": "json"}

lineas = ["erDiagram"]
for tabla in Base.metadata.sorted_tables:
    lineas.append(f"    {tabla.name} {{")
    for c in tabla.columns:
        tipo = TIPOS.get(str(c.type).split("(")[0], str(c.type).lower())
        clave = "PK" if c.primary_key else ("FK" if c.foreign_keys else "")
        lineas.append(f"        {tipo} {c.name} {clave}".rstrip())
    lineas.append("    }")
for tabla in Base.metadata.sorted_tables:
    for c in tabla.columns:
        for fk in c.foreign_keys:
            padre = fk.column.table.name
            opcional = "o|" if c.nullable else "||"
            lineas.append(f'    {padre} {opcional}--o{{ {tabla.name} : "{c.name}"')
lineas.append("    elemento_vectorial ||--|| vec_elementos : \"id (sqlite-vec)\"")
lineas.append("    vec_elementos {\n        int id PK\n        int entrevista_id\n        float_array embedding\n    }")
print("\n".join(lineas))
