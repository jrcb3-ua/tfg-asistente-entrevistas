# Modelo de datos

> Última actualización: 2026-12-14 · Tarjeta 1.6 · ADR-003 (SQLite) y ADR-004 (sqlite-vec)

El esquema está definido en `src/asistente/persistencia/esquema.py`. Este diagrama se genera a partir de él con `uv run python docs/tfg/herramientas/generar_er.py`, así que siempre coincide con el código. Se crea con `asistente bd crear`.

```mermaid
erDiagram
    entrevista {
        int id PK
        string titulo
        string tipo
        datetime fecha
        string idioma
        string estado
        text resumen_final
        datetime creada
    }
    bloque {
        int id PK
        int entrevista_id FK
        int numero
        float inicio
        float fin
        string cerrado_por
        text resumen
        text resumen_global
        json afirmaciones_no_respaldadas
    }
    documento {
        int id PK
        int entrevista_id FK
        string tipo
        string nombre_fichero
        text texto
        datetime subido
    }
    elemento_vectorial {
        int id PK
        int entrevista_id FK
        string clave
        text texto
        json metadatos
    }
    participante {
        int id PK
        int entrevista_id FK
        string rol
        string nombre
        blob huella_voz
    }
    registro_log {
        int id PK
        int entrevista_id FK
        datetime instante
        string tipo
        json datos
    }
    consentimiento {
        int id PK
        int entrevista_id FK
        int participante_id FK
        bool transcribir
        bool grabar_audio
        text texto_aceptado
        string metodo
        datetime fecha
    }
    fragmento {
        int id PK
        int documento_id FK
        int orden
        text texto
    }
    segmento {
        int id PK
        int entrevista_id FK
        int bloque_id FK
        float inicio
        float fin
        text texto
        string hablante
        string rol
        float confianza
        bool editado
    }
    tema {
        int id PK
        int entrevista_id FK
        string titulo
        text descripcion
        string origen
        int orden
        string estado
        int cubierto_en_bloque_id FK
    }
    sugerencia {
        int id PK
        int entrevista_id FK
        int bloque_id FK
        int tema_id FK
        text texto
        text justificacion
        json fuentes
        string origen
        string estado
        datetime creada
        datetime actualizada
    }
    entrevista ||--o{ bloque : "entrevista_id"
    entrevista ||--o{ documento : "entrevista_id"
    entrevista ||--o{ elemento_vectorial : "entrevista_id"
    entrevista ||--o{ participante : "entrevista_id"
    entrevista ||--o{ registro_log : "entrevista_id"
    entrevista ||--o{ consentimiento : "entrevista_id"
    participante o|--o{ consentimiento : "participante_id"
    documento ||--o{ fragmento : "documento_id"
    entrevista ||--o{ segmento : "entrevista_id"
    bloque o|--o{ segmento : "bloque_id"
    entrevista ||--o{ tema : "entrevista_id"
    bloque o|--o{ tema : "cubierto_en_bloque_id"
    entrevista ||--o{ sugerencia : "entrevista_id"
    bloque o|--o{ sugerencia : "bloque_id"
    tema o|--o{ sugerencia : "tema_id"
    elemento_vectorial ||--|| vec_elementos : "id (sqlite-vec)"
    vec_elementos {
        int id PK
        int entrevista_id
        float_array embedding
    }
```

## Tablas y requisitos que cubren

| Tabla | Qué guarda | Requisitos |
|---|---|---|
| `entrevista` | Título, tipo, fecha, idioma, estado (preparada, en curso, finalizada) y resumen final | RF-01, RF-02, RF-25, RF-32 |
| `participante` | Entrevistador o entrevistado, nombre y huella de voz opcional | RF-03, RF-04 |
| `documento` / `fragmento` | Documentos de preparación (texto extraído) y sus trozos indexados | RF-05, RF-06 |
| `tema` | Temas del guion, su origen y si están cubiertos (y en qué bloque) | RF-07, RF-08, RF-22 |
| `segmento` | Transcripción: texto, hablante, rol, tiempos, confianza y si se editó | RF-13, RF-31 |
| `bloque` | Bloques conversacionales: límites, motivo de cierre, resumen, resumen global y afirmaciones no respaldadas | RF-15 a RF-17, RF-24 |
| `sugerencia` | Preguntas a priori y en directo con justificación, fuentes citadas y estado | RF-19 a RF-21, RF-23, RF-27 |
| `registro_log` | Log auditable: llamadas al LLM (tokens, coste, tiempo), cambios de estado y avisos | RF-23, RF-39, RNF-06 |
| `consentimiento` | Consentimiento para transcribir y, aparte, para grabar el audio | RF-14, RF-41 |
| `elemento_vectorial` + `vec_elementos` | Textos del RAG (fragmentos y resúmenes de bloque) y sus vectores | RF-06, RF-18 |
| `meta` | Dimensión de los vectores; evita mezclar modelos de embeddings sin reindexar | RNF-02 |

## Decisiones de diseño

- **Borrado completo de una entrevista (RF-43).** Todas las tablas dependientes tienen `ON DELETE CASCADE` y las claves foráneas se activan en cada conexión. Los vectores de la tabla virtual los borra `AlmacenSqliteVec.borrar_entrevista` en la misma transacción. Hay tests de ambos casos (`tests/test_persistencia.py`).
- **Estado exacto en la BD y semántica en el RAG.** Lo que debe ser exacto (qué temas están cubiertos, qué preguntas se hicieron, el estado de cada sugerencia) está en tablas relacionales. El RAG solo se usa para recuperar contexto por similitud.
- **Trazabilidad de las sugerencias.** `sugerencia.fuentes` guarda los IDs de los segmentos y fragmentos que justifican cada pregunta, y `registro_log` conserva cada llamada al LLM con sus tokens.
- **Contraseña de acceso (RF-42).** No está en este esquema: es configuración de la aplicación y se añade en la tarjeta 5.5, guardando solo el hash (RNF-13).
