# Registro de funcionalidades

(Una entrada por funcionalidad, en orden cronológico. No reescribir entradas antiguas; si algo cambia después, añadir una nota fechada.)

> El Sprint 0 es de investigación y no implementa funcionalidades del producto. Su trabajo está documentado en `BIBLIOGRAFIA.md`, `ANALISIS_HERRAMIENTAS.md`, `SPECS.md`, `experimentos/2026-12-12_poc_offline.md` y `dataset/CATALOGO.md`. El Sprint 1 empieza las entradas.

---


## [2026-12-14] Arquitectura desacoplada: puertos, fakes y orquestador de la sesión en directo
- **Tarjeta de Trello:** 1.4 Arquitectura desacoplada, interfaces de proveedores y justificación del stack · 1.5 Tecnología de la interfaz y canal en tiempo real
- **Requisitos cubiertos:** RNF-02, RNF-05 (diseño y test con fakes), RNF-15; esquema del canal para RF-11, RF-19 a RF-22, RF-26, RF-27
- **Descripción:** Modelos de datos (`nucleo/modelos.py`), seis puertos con contrato (`nucleo/puertos.py`) y sus fakes (`nucleo/fakes.py`), orquestador asíncrono de la sesión en directo con ASR y diarización en hilos y cola acotada para el LLM (`nucleo/orquestador.py`), fusión temporal inicial por evento (`fusion/fusion.py`) y esquema versionado de mensajes del WebSocket (`ui/mensajes.py`). Documentación con diagramas de componentes, despliegue y secuencia en `docs/tfg/ARQUITECTURA.md`.
- **Tecnologías añadidas:** Python 3.12 (ADR-002), FastAPI + uvicorn[standard] y Pydantic (ADR-005), Mermaid para los diagramas.
- **Decisiones de diseño relevantes:** ADR-002 (Python), ADR-003 (SQLite), ADR-004 (sqlite-vec), ADR-005 (interfaz web + WebSocket). Política de la cola del LLM: descartar el trabajo más antiguo en lugar de bloquear, porque en directo prima la actualidad. Fusión por evento completo y no por palabra (lección de la PoC 0.3).
- **Tests añadidos:** `tests/test_arquitectura.py::test_fakes_cumplen_los_puertos` → RNF-02 · `::test_llm_lento_no_bloquea_la_transcripcion` → RNF-05 · `::test_segmentos_con_rol` · `::test_almacen_memoria_filtra_y_borra` · `::test_mensajes_ida_y_vuelta` · `::test_fuente_tiempo_real_dura_lo_que_el_audio`.
- **Experimentos:** `docs/tfg/experimentos/2026-12-14_almacen_vectorial_y_canal.md` (sqlite-vec: consulta filtrada 0,37-0,57 ms frente a 4,6-6,6 ms de Chroma y LanceDB; WebSocket: ida y vuelta 0,10 ms de mediana).
- **Problemas encontrados → Solución final:**
  - Problema: el diagrama de componentes declaraba varios nodos con `&` dentro de un subgrafo, sintaxis que Mermaid solo admite en enlaces. → Solución: un nodo por línea; los tres diagramas se validaron generándolos con mermaid-cli.
  - Problema: los motores ASR y de diarización son síncronos y costosos, y bloquearían el bucle de eventos. → Solución: ejecución en hilos con `asyncio.to_thread`.
- **Estado de verificación:** ver la entrada de verificación del 2026-12-14 al final del Sprint 1.
- **Pendiente / deuda técnica:** la política de cierre de bloques es provisional (cada N segundos) hasta la tarjeta 4.1; la fuente de audio del navegador llega en la 2.1.

---

## [2026-12-14] Repositorio base, entorno reproducible y esquema de base de datos
- **Tarjeta de Trello:** 1.6 Repositorio base, entorno reproducible y esquema de BD
- **Requisitos cubiertos:** RNF-12, RNF-14; base de datos para RF-13, RF-23, RF-41, RF-43
- **Descripción:** Proyecto con estructura por módulos en `src/asistente/`, dependencias fijadas con uv (`uv.lock`, 51 paquetes), imagen Docker con PyTorch 2.11 + CUDA 12.8 (`docker/Dockerfile`) y `compose.yaml` con los servicios `app` y `pruebas`. Esquema SQLite con SQLAlchemy de 11 tablas + tabla virtual de sqlite-vec, adaptador `AlmacenSqliteVec`, diagrama entidad-relación generado desde el código (`docs/tfg/MODELO_DATOS.md`), CLI `asistente` y lanzadores de Windows (`scripts\windows\tareas.ps1 -Accion instalar`, `scripts\windows\tareas.ps1 -Accion pruebas`, `scripts\windows\tareas.ps1 -Accion todo`).
- **Tecnologías añadidas:** uv 0.11, SQLAlchemy 2.1.10, sqlite-vec 0.1.9, pytest 9.2 + pytest-asyncio, ruff 0.17, Docker Compose.
- **Decisiones de diseño relevantes:** ADR-003 y ADR-004. Las dependencias de los modelos no van en `uv.lock`, sino en `docker/requirements-ml.txt` + Dockerfile, porque PyTorch con CUDA sale de un índice propio con versión local (`+cu128`). Claves foráneas y modo WAL activados en cada conexión. Tabla `meta` que impide mezclar dimensiones de embeddings sin reindexar.
- **Tests añadidos:** `tests/test_persistencia.py::test_esquema_crea_todas_las_tablas` · `::test_crear_esquema_es_idempotente_y_protege_la_dimension` · `::test_borrar_entrevista_borra_todo_en_cascada` → RF-43 · `::test_almacen_sqlite_vec_cumple_el_puerto` → RNF-02 · `::test_almacen_rechaza_dimension_incorrecta`.
- **Experimentos:** ninguno nuevo (ver el de almacén vectorial).
- **Problemas encontrados → Solución final:**
  - Problema: el entorno de Claude no puede descargar imágenes de Docker Hub ni de ghcr.io, así que la imagen no se puede construir allí. → Solución: `uv` se instala desde PyPI en lugar de copiarlo de ghcr.io; los pasos de instalación de la imagen se simularon en una carpeta limpia (34 tests correctos), y la construcción real se valida en el equipo de referencia.
  - Problema: en el equipo del autor, `tar` no puede sobrescribir ficheros, porque el borrado está deshabilitado en la carpeta conectada. → Solución: escribir el contenido sobre el fichero existente.
- **Estado de verificación:** ver la verificación del Sprint 1.
- **Pendiente / deuda técnica:** la contraseña de acceso (RF-42) se añade en la 5.5. Las migraciones del esquema (p. ej. Alembic) se introducirán si el esquema cambia con datos reales.

---

## [2026-12-14] Banco de evaluación: fuente desde archivo, WER, DER, acierto de rol y latencia
- **Tarjeta de Trello:** 1.3 Banco de evaluación: fuente de audio desde archivo y métricas WER/DER/latencia
- **Requisitos cubiertos:** RF-10, RF-38 (WER, DER y latencia; las métricas de resumen son de la 6.1)
- **Descripción:** `FuenteArchivo` reproduce un WAV en tiempo real (reloj sin deriva) o acelerado, siempre con los mismos bloques. Métricas: WER con jiwer y normalización propia en castellano (cifras a palabras, puntuación, muletillas), DER con pyannote.metrics (collar de 0,25 s, solapes incluidos, UEM explícito), acierto de rol (un DER bajo no garantiza acertar quién es el entrevistador) y latencia del texto parcial y confirmado. Comando `asistente evaluar` con registro de motores por nombre: guarda en `docs/tfg/experimentos/evaluaciones/` un informe JSON + Markdown con fecha, equipo y configuración. El texto transcrito va aparte, fuera del repositorio.
- **Tecnologías añadidas:** jiwer 4.0.0, pyannote.metrics 4.3.0, num2words 0.5.14.
- **Decisiones de diseño relevantes:** formato de referencia `[inicio - fin] ROL: texto`, del que se derivan el texto (WER) y el RTTM (DER). Las hipótesis de los informes se guardan con los datos y no en el repositorio, porque son contenido derivado de las entrevistas (RNF-12).
- **Tests añadidos:** `tests/test_evaluacion.py`: normalización (6 casos), WER y DER con casos calculados a mano, acierto de rol con roles cruzados (DER 0 % pero acierto de rol 0 %), validación del formato, fuente repetible (huella SHA-256 idéntica en tres modos) → criterio 1 de 1.3, banco de extremo a extremo con oráculos (WER 0, DER < 2 %, latencia igual al retraso configurado) → criterio 2 de 1.3, y CLI.
- **Experimentos:** ninguno aún (el banco se usará en 1.1 y 1.2).
- **Problemas encontrados → Solución final:**
  - Problema: pyannote.metrics avisaba de que aproximaba el intervalo evaluado (UEM). → Solución: se le pasa explícitamente [0, duración del audio].
  - Problema: al evaluar solo los primeros N segundos, el último turno quedaba cortado y penalizaba palabras a medias. → Solución: se corta al final del último turno completo.
- **Estado de verificación:** ver la verificación del Sprint 1.
- **Pendiente / deuda técnica:** los motores reales se registran en 1.1 y 1.2.

---

## [2026-12-14] Pre-anotación del dataset y normas de anotación
- **Tarjeta de Trello:** 1.7 Dataset (B): pre-anotación automática y corrección manual de referencias
- **Requisitos cubiertos:** RNF-19 (en curso)
- **Descripción:** `asistente referencias preanotar` genera para cada fragmento un borrador con faster-whisper large-v3 (haz 5, marcas por palabra) y pyannote community-1 (salida exclusiva). Asigna hablantes por palabra, suaviza islas de 1-2 palabras, agrupa en líneas por hablante y deduce los roles. Escribe el borrador intacto, una copia para corregir marcada «SIN REVISAR», la lista de palabras dudosas y los metadatos. `referencias validar` comprueba el formato, genera el RTTM y rechaza lo no revisado. Normas en `dataset/NORMAS_ANOTACION.md`; estado de cada borrador en `dataset/REVISION_BORRADORES.md`.
- **Tecnologías añadidas:** ninguna nueva (faster-whisper y pyannote ya estaban en la imagen).
- **Decisiones de diseño relevantes:** el borrador usa un modelo distinto del de directo (large-v3 offline frente a turbo/streaming) para no sesgar la referencia; se propone medir el sesgo transcribiendo desde cero 2 minutos de E05.
- **Tests añadidos:** `tests/test_preanotacion.py` (asignación por solape y cercanía, suavizado, agrupación, roles con preguntas retóricas y tercer hablante, bloqueo de referencias sin revisar).
- **Experimentos:** ejecución en el equipo de referencia: los 10 fragmentos (unos 145 min) en unos 20 min; RTF del ASR large-v3 entre 0,05 y 0,11; diarización unos 28 s por fragmento.
- **Problemas encontrados → Solución final:**
  - Problema: la regla de roles «quien hace más preguntas es el entrevistador» falló en 4 de 10 (E01, E02, E07, E09). → Solución: se intercambiaron los roles en esas cuatro referencias y se adoptó «habla menos» (8 de 10 sobre los mismos datos). Ninguna regla textual es fiable, lo que respalda la huella de voz en directo (RF-04, 1.2).
  - Problema: el test de `.gitignore` fallaba dentro del contenedor porque el fichero no estaba montado. → Solución: montarlo en solo lectura en `compose.yaml`.
- **Estado de verificación:** borradores generados y revisados por muestreo; la corrección manual está pendiente (autor).
- **Pendiente / deuda técnica:** corregir las 10 referencias (E02, E07 y E05 primero), validarlas y registrarlas en el catálogo.

---

## [2026-12-15] Tramos EXCLUIR en las referencias (voz no anotable)
- **Tarjeta de Trello:** 1.7 Dataset (B) · afecta al banco de 1.3
- **Requisitos cubiertos:** RF-38 (rigor de WER y DER), RNF-19
- **Descripción:** Nuevo tipo de línea `[inicio - fin] EXCLUIR: motivo` en las referencias. Esos tramos no cuentan para el WER (se quitan de la referencia y de la hipótesis, palabra a palabra) ni para el DER (se restan del intervalo evaluado, UEM). `referencias validar` genera además `EXX.uem`, y el informe de `evaluar` muestra los segundos excluidos por fragmento.
- **Tecnologías añadidas:** ninguna.
- **Decisiones de diseño relevantes:** excluir es preferible a dejar huecos sin anotar, porque un hueco penaliza a cualquier motor que transcriba esa voz (inserciones en el WER, falsa alarma en el DER), y es preferible a inventar el texto.
- **Tests añadidos:** `test_excluir_se_lee_y_no_cuenta`, `test_der_ignora_zonas_excluidas`, `test_hipotesis_sin_palabras_en_zonas_excluidas` (39 tests en total).
- **Problemas encontrados → Solución final:**
  - Problema: en E07 el entrevistador (videollamada, unos 6 dB más bajo) apenas lo detectan large-v3 ni pyannote; el autor dejó líneas sin tiempo y tramos sin transcribir. → Solución: líneas situadas con las marcas por palabra o con el mapa de voz del audio (silencedetect a −40 dB), y 28 tramos EXCLUIR (262 s). Pendiente evaluar una normalización de ganancia en 1.1/1.2.
- **Estado de verificación:** tests correctos; E07 validada.

---

## [2026-12-17] Candidatos de ASR en streaming y diarización en línea, y banco con latencia simulada
- **Tarjeta de Trello:** 1.1 Comparativa de motores ASR en streaming · 1.2 Comparativa de diarización en tiempo real
- **Requisitos cubiertos:** RNF-04, RNF-07, RNF-08, RNF-15 (decisiones en ADR-006 y ADR-007)
- **Descripción:**
  - Adaptadores del puerto `MotorASR` en `src/asistente/asr/`:
    - Whisper en streaming con LocalAgreement-n (implementación propia según Macháček et al., 2023);
    - línea base VAD + Whisper por enunciado;
    - Vosk.
  - Adaptadores del puerto `Diarizador` en `src/asistente/diarizacion/en_linea.py`:
    - verificación contra la huella del entrevistador;
    - agrupamiento incremental (idea de diart);
    - pyannote offline como cota superior.
  - Control automático de ganancia causal (`audio/ganancia.py`) para las voces de bajo nivel.
  - Banco ampliado:
    - modo acelerado con latencia simulada a partir del cómputo medido (`evaluacion/cronometro.py`);
    - latencia por palabra;
    - DER y rol medidos sobre los turnos del diarizador (nuevo evento `turnos` del orquestador);
    - registro de la huella;
    - medida de VRAM y RAM (`evaluacion/recursos.py`);
    - ASR «ninguno» para medir solo la diarización.
  - Comando `asistente modelos` para descargar los modelos de Vosk. Acciones `comparativas` (con `-Solo` para repetir un subconjunto), `s1final` y `candidatos` de `scripts\windows\tareas.ps1`.
- **Tecnologías añadidas:**
  - vosk 0.3.45 con los modelos vosk-model-es-0.42 y vosk-model-small-es-0.42;
  - Silero VAD (incluido en faster-whisper);
  - WeSpeaker ResNet34 (`pyannote/wespeaker-voxceleb-resnet34-LM`) para *embeddings* de hablante.
- **Decisiones de diseño relevantes:**
  - La comparativa usa latencia simulada «consciente del cómputo» para medir 11 candidatos en ≈ 2 h en lugar de ≈ 7 h. La combinación elegida se confirma en tiempo real.
  - La lógica de streaming recibe el transcriptor y el extractor como funciones, para probarla sin modelos.
- **Tests añadidos:** `tests/test_streaming_s1.py` (9 tests):
  - LocalAgreement confirma solo lo estable, sin repetir ni truncar;
  - recorte del búfer;
  - contexto sin texto del búfer;
  - segmentación por VAD;
  - huella y agrupamiento sobre una partitura sintética;
  - reloj simulado con y sin cola;
  - AGC.
  
  Además, 2 tests del banco en modo simulado y de solo diarización. 50 tests en total.
- **Experimentos:** `experimentos/2026-12-17_asr_y_diarizacion_streaming.md`.
- **Problemas encontrados → Solución final:**
  - Problema: diart 0.9.2 exige numpy<2 y pyannote.audio<3.1. → Solución: se descarta y su enfoque se reimplementa (`agrupamiento`).
  - Problema: tras reconstruir la imagen para añadir Vosk, los cuatro candidatos de Whisper fallaron con «libcublas.so.12 is not found». La nueva versión de los paquetes de NVIDIA de PyTorch cambió de carpeta, y el *entrypoint* buscaba `nvidia.cublas.lib`. → Solución:
    - el *entrypoint* busca las librerías por nombre de fichero;
    - el adaptador importa PyTorch antes que CTranslate2;
    - se repitieron solo esos candidatos (`-Solo whisper`).
  - Problema: la primera versión de LocalAgreement-2 borraba tramos de 4-7 palabras (WER 22,5 % frente a 15,0 % de la línea base). → Solución: el contexto (`initial_prompt`) solo incluye lo confirmado que ya salió del búfer, con un test de regresión.
  - Problema: en E08 el ruido de fondo supera −50 dB y el mapa de silencios lo marcaba todo como voz. → Solución: umbral de −42 dB para ese fragmento.
- **Estado de verificación:** 50 tests correctos. Experimento completo (sección 4: prueba en tiempo real). RNF-04, RNF-07 y RNF-08 pasan a «Parcial»: se cumplen en 3 fragmentos y falta medirlos con los 10 (6.1). RNF-15 avanza con ADR-006 y ADR-007.
- **Pendiente / deuda técnica:**
  - Repetir con los 10 fragmentos (6.1).
  - Valorar SimulStreaming y Streaming Sortformer si hiciera falta más calidad o menos latencia.
  - La huella del banco sale de la propia grabación.
