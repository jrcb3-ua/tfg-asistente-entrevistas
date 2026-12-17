# Registro de decisiones (ADR)

> Última actualización: 2026-12-17

Cada decisión tecnológica o de diseño con alternativas se registra aquí con la skill `tfg-decision`: contexto, alternativas, criterios, comparativa con datos, decisión y consecuencias. Los resultados medidos están en `experimentos/`.

| ID | Decisión | Estado | Fecha | Tarjeta |
|----|----------|--------|-------|---------|
| ADR-001 | Ejecutar los modelos de IA en un contenedor Docker con GPU | Aceptada | 2026-12-14 | 0.3 |
| ADR-002 | Python 3.12 como lenguaje del sistema | Aceptada | 2026-12-14 | 1.4 |
| ADR-003 | SQLite (con SQLAlchemy) como base de datos relacional | Aceptada | 2026-12-14 | 1.4 |
| ADR-004 | sqlite-vec como base vectorial, en el mismo fichero SQLite | Aceptada | 2026-12-14 | 1.4 |
| ADR-005 | Interfaz web local (FastAPI + navegador) con canal WebSocket | Aceptada | 2026-12-14 | 1.5 |
| ADR-006 | ASR en streaming: Whisper large-v3-turbo con LocalAgreement-2 (faster-whisper, GPU) | Aceptada | 2026-12-17 | 1.1 |
| ADR-007 | Diarización en directo: verificación contra la huella del entrevistador (WeSpeaker) con control de ganancia | Aceptada | 2026-12-17 | 1.2 |

## Decisiones pendientes (de `SPECS.md`, RNF-15)

| Decisión | Tarjeta | Datos de partida ya disponibles |
|---|---|---|
| Modelo LLM local y de embeddings | 3.2, 3.3 | — |
| Criterio de cierre de bloque | 4.1 | Bibliografía T3 |
| Método de detección de alucinaciones | 4.3 | Bibliografía T5 |

---

## ADR-001 · Entorno de ejecución de los modelos: contenedor Docker con GPU

- **Fecha:** 2026-12-14 · **Tarjeta:** 0.3 · **Requisitos:** RNF-16 (viabilidad en el equipo de referencia), RNF de latencia ≤ 3 s, ejecución local.
- **Contexto:** en el equipo de referencia (Windows 11, RTX 2060) PyTorch con CUDA no se puede cargar: Smart App Control bloquea sus DLL (`WinError 4551`). No admite excepciones, y desactivarlo es irreversible sin reinstalar Windows. El usuario no quiere modificar la configuración de seguridad del sistema y pide una solución válida para cualquier sistema.
- **Alternativas:**
  1. Desactivar Smart App Control y ejecutar en nativo → descartada por el usuario (cambia la seguridad del sistema de forma irreversible).
  2. Ejecutar solo en CPU en nativo → descartada: las DLL de PyTorch CPU tampoco están garantizadas frente a Smart App Control, y en CPU solo es viable Whisper *small* (ver experimento 2026-12-12, «Diferencia GPU / CPU»).
  3. **Contenedor Linux (Docker) con acceso a GPU** → elegida.
- **Criterios:** no tocar la configuración del sistema · portabilidad (Windows, Linux, macOS) · uso de la GPU · reproducibilidad para la evaluación y la defensa.
- **Decisión:** los modelos (ASR, diarización y, previsiblemente, el LLM) se ejecutan en contenedores Docker basados en Linux; con GPU NVIDIA usan CUDA (`--gpus all`, Docker Desktop + WSL2 en Windows), y sin ella caen a CPU.
- **Consecuencias:** + entorno reproducible y versionado (Dockerfile), + mismo comportamiento en cualquier sistema, + la imagen sirve de base para el backend definitivo. − Requiere Docker Desktop; − la primera construcción descarga unos 4-5 GB; − el acceso al micrófono desde el contenedor no es directo en Windows, así que en la arquitectura (1.6) la captura de audio irá en el cliente y se enviará al backend por red. **Confirmado con medidas (14/12/2026):** en Docker con la RTX 2060, RTF total 0,077 (turbo + pyannote); en CPU, pyannote supera 2,8 de RTF. Ver experimento 2026-12-12.

---

## ADR-002 · Lenguaje del sistema: Python 3.12

- **Fecha:** 2026-12-14 · **Tarjeta:** 1.4 · **Requisitos:** RNF-02, RNF-14, RNF-15.
- **Estado:** Aceptada (basada en documentación y en la PoC 0.3, sin medición comparativa propia).
- **Contexto:** el sistema combina ASR en streaming, diarización, LLM local, embeddings y una interfaz. El enunciado recomienda Python y pide justificarlo.
- **Alternativas** (consulta 14/12/2026):
  1. **Python 3.12.** Todo el ecosistema de modelos necesario tiene aquí su interfaz principal: faster-whisper, Whisper-Streaming/SimulStreaming, pyannote.audio, diart, NeMo, Resemblyzer, cliente de Ollama, sentence-transformers, jiwer y pyannote.metrics.
  2. **TypeScript (Node.js).** Muy bueno para interfaces y WebSockets, pero solo accede a los modelos mediante servicios externos o *bindings* parciales; la diarización (pyannote, NeMo) no tiene equivalente.
  3. **C# / .NET.** Integración nativa con Windows (ONNX Runtime, Whisper.net), pero sin diarización de referencia ni herramientas de evaluación estándar; y con ADR-001 la integración con Windows deja de ser una ventaja.
- **Criterios:** disponibilidad de los modelos candidatos (peso alto), herramientas de evaluación (WER/DER), rapidez de prototipado, rendimiento suficiente, conocimiento del autor.
- **Comparativa:**

| Criterio | Python 3.12 | TypeScript | C# / .NET | Fuente |
|---|---|---|---|---|
| ASR candidatos de 1.1 | Todos | Solo vía servicio | Parcial (Whisper.net, Vosk) | Documentación de cada proyecto |
| Diarización candidata de 1.2 | Todas (pyannote, diart, NeMo) | Ninguna | Ninguna nativa | Ídem |
| Métricas WER / DER estándar | jiwer, pyannote.metrics | Implementación propia | Implementación propia | Ídem |
| Rendimiento | Suficiente: el cómputo pesado está en C++/CUDA (CTranslate2, PyTorch). PoC: RTF 0,077 | — | — | experimento 2026-12-12 |
| Funcionamiento en el equipo de referencia | Comprobado (Docker, ADR-001) | — | — | experimento 2026-12-12 |

- **Decisión:** Python 3.12. Es la única opción con acceso directo a todos los candidatos que hay que comparar y a las métricas estándar, y la PoC ya demostró que el rendimiento es suficiente porque el cómputo intensivo se hace en bibliotecas nativas. Se fija la versión 3.12 (y no 3.13) porque es la que usan la imagen Docker y las ruedas de PyTorch con CUDA validadas en la PoC.
- **Consecuencias:** + un solo lenguaje para backend, modelos y evaluación; + prototipado rápido. − El GIL obliga a ejecutar el cómputo pesado en hilos que liberan el GIL (CTranslate2 y PyTorch lo hacen) o en procesos; el orquestador lo tiene en cuenta (ARQUITECTURA §4). − La interfaz se escribe aparte en HTML/JS (ADR-005).
- **Se reconsideraría si:** hiciera falta una aplicación de escritorio nativa sin Docker, o un motor clave solo existiera en otro ecosistema.

---

## ADR-003 · Base de datos relacional: SQLite con SQLAlchemy

- **Fecha:** 2026-12-14 · **Tarjeta:** 1.4 · **Requisitos:** RNF-01, RNF-12, RNF-14, RF-13, RF-23, RF-43.
- **Estado:** Aceptada (basada en documentación; el volumen de datos es pequeño y no exige medición de rendimiento).
- **Contexto:** hay que guardar el estado exacto de cada entrevista: participantes, documentos, temas, segmentos, bloques, sugerencias, log y consentimientos. Es una aplicación de un solo usuario en un portátil. Una entrevista de 20 minutos produce unos cientos de segmentos.
- **Alternativas** (consulta 14/12/2026):
  1. **SQLite 3.5x** (incluida en Python) con **SQLAlchemy 2.1** como capa de acceso.
  2. **PostgreSQL** (psycopg 3.3): servidor completo, con pgvector para vectores.
  3. **DuckDB 2.0**: base embebida orientada a analítica.
- **Criterios:** funcionamiento local sin servicios (alto), instalación y copia de seguridad simples, integridad transaccional, borrado completo de una entrevista, soporte de vectores en el mismo sistema, portabilidad.
- **Comparativa:**

| Criterio | SQLite | PostgreSQL | DuckDB |
|---|---|---|---|
| Servicio adicional | No (un fichero) | Sí (servidor o contenedor) | No (un fichero) |
| Transacciones ACID y claves foráneas | Sí (activando `PRAGMA foreign_keys`) | Sí | Sí |
| Escrituras pequeñas y frecuentes (un segmento cada pocos segundos) | Adecuada (modo WAL) | Adecuada | Pensada para analítica por lotes |
| Vectores en el mismo sistema | Sí, con sqlite-vec (ADR-004) | Sí, con pgvector | Extensión VSS experimental |
| Copia de seguridad / borrado | Copiar o borrar un fichero; `DELETE` en cascada | Volcado del servidor | Copiar un fichero |

- **Decisión:** SQLite, accedida mediante SQLAlchemy 2.x. Cubre de sobra el volumen de un solo usuario, no añade ningún servicio, cabe en el volumen de datos del contenedor y admite vectores con sqlite-vec en el mismo fichero. SQLAlchemy desacopla el código del motor: migrar a PostgreSQL solo cambiaría la URL de conexión y el adaptador vectorial.
- **Consecuencias:** + cero administración; + el modelo de datos es portable. − Un solo escritor a la vez: suficiente aquí, porque solo escribe el backend. − Hay que activar explícitamente las claves foráneas y el modo WAL (se hace al abrir la conexión).
- **Se reconsideraría si:** el sistema pasara a ser multiusuario o en red.

---

## ADR-004 · Base vectorial: sqlite-vec en el mismo fichero SQLite

- **Fecha:** 2026-12-14 · **Tarjeta:** 1.4 · **Requisitos:** RNF-01, RNF-02, RF-06, RF-18, RF-43.
- **Estado:** Aceptada.
- **Contexto:** el RAG indexa fragmentos de los documentos de preparación y resúmenes de bloque, y recupera los más relevantes en cada bloque. El volumen por entrevista es de cientos o pocos miles de vectores.
- **Alternativas** (consulta 14/12/2026): sqlite-vec 0.1.9, Chroma 1.5.9, LanceDB 0.42.1.
- **Criterios:** latencia de consulta con filtro por entrevista (medio), exactitud (medio), borrado completo de una entrevista (alto, RF-43), número de dependencias y de almacenes a gestionar (alto), madurez (medio).
- **Comparativa** (10 000 vectores de 384 dimensiones en 20 entrevistas; detalle en `experimentos/2026-12-14_almacen_vectorial_y_canal.md`):

| Criterio | sqlite-vec | Chroma | LanceDB |
|---|---|---|---|
| Consulta k=5 filtrada (mediana) | **0,37-0,57 ms** | 4,6-5,6 ms | 5,9-6,6 ms |
| Recall@5 | 1,00 (exacta) | 0,999-1,00 | 1,00 |
| Borrado de una entrevista | 29-30 ms | 102-125 ms | **2,6-2,8 ms** |
| Paquetes instalados | **2** | 84 | 16 |
| Almacenes que gestionar | **1 (el mismo `.db`)** | 2 | 2 |
| Madurez | Versión 0.x (riesgo de cambios de API) | Estable, muy extendida | Activa, versión 0.x |

- **Decisión:** sqlite-vec. Los tres motores responden en milisegundos, así que el rendimiento no decide. Lo que decide es que sqlite-vec guarda los vectores en la misma base que los datos relacionales: un único fichero que copiar o cifrar, y un borrado de entrevista transaccional (relacional + vectores). Además añade una sola dependencia. El riesgo de su versión 0.x queda acotado por el puerto `AlmacenVectorial`: cambiar a LanceDB o Chroma solo requiere otro adaptador.
- **Consecuencias:** + simplicidad y coherencia de datos; + búsqueda exacta. − La búsqueda es por fuerza bruta (sin índice aproximado): suficiente hasta cientos de miles de vectores, muy por encima de este proyecto. − Requiere que el SQLite de Python permita cargar extensiones (sí en la imagen Docker basada en Debian).
- **Se reconsideraría si:** se indexaran colecciones muy grandes (p. ej. todo un archivo de entrevistas) o se necesitara búsqueda híbrida avanzada.

---

## ADR-005 · Interfaz web local (FastAPI + navegador) con canal WebSocket

- **Fecha:** 2026-12-14 · **Tarjeta:** 1.5 · **Requisitos:** RNF-10, RNF-11, RNF-15, RF-09, RF-26 a RF-30, RF-35.
- **Estado:** Aceptada.
- **Contexto:** la interfaz tiene seis vistas; la vista en directo debe leerse de un vistazo (letra grande tipo teleprompter) y actualizarse sin bloquearse. Por ADR-001, los modelos se ejecutan en un contenedor Linux, que en Windows no accede al micrófono ni muestra ventanas.
- **Alternativas** (consulta 14/12/2026):
  1. **Backend FastAPI (0.168) + interfaz web local** servida por el propio backend y abierta en el navegador; canal WebSocket. Opcionalmente, un envoltorio de escritorio (Tauri) más adelante.
  2. **Aplicación de escritorio PySide6 6.12 (Qt)** con señales Qt hacia la interfaz.
  3. **Flet 1.1** (interfaz Flutter escrita en Python).
- **Criterios:** compatibilidad con ADR-001 (alto), captura de micrófono (alto), legibilidad y control tipográfico (alto), multiidioma (medio), empaquetado en Windows (medio), desacoplamiento del backend (alto), latencia del canal (medio).
- **Comparativa:**

| Criterio | FastAPI + web | PySide6 | Flet | Fuente |
|---|---|---|---|---|
| Encaje con el backend en Docker | Natural: el contenedor publica un puerto | La interfaz correría nativa en Windows y necesitaría igualmente un canal de red con el backend | Ídem | ADR-001 |
| Micrófono | `getUserMedia` en el navegador (contexto seguro en `localhost`), con selección de dispositivo | Nativo (Qt Multimedia) | Limitado | Documentación |
| Tipografía grande y temas | CSS completo | Qt Style Sheets | Widgets Flutter | Documentación |
| Multiidioma | Catálogos JSON en el cliente | Qt Linguist | Manual | Documentación |
| Riesgo con Smart App Control | Ninguno (el navegador ya es de confianza) | DLL de Qt en un entorno virtual: no comprobado | Binario Flutter: no comprobado | experimento 2026-12-12 |
| Latencia del canal | Ida y vuelta 0,10 ms (mediana), 0,63 ms (p95) | Señales en proceso (despreciable) | Canal interno | experimento 2026-12-14 |

- **Decisión:** backend FastAPI con interfaz web local y canal WebSocket. Es la única opción que encaja de forma natural con la ejecución en Docker: el navegador captura el micrófono y muestra la interfaz, y el contenedor hace el cómputo. El canal medido consume menos del 0,1 % del presupuesto de latencia. Además, el backend queda totalmente desacoplado de la interfaz mediante un esquema de mensajes versionado (`src/asistente/ui/mensajes.py`, ARQUITECTURA §6).
- **Consecuencias:** + interfaz y backend independientes y probables por separado; + sin instalación en Windows aparte de Docker. − La interfaz se escribe en HTML/CSS/JS: se usará JavaScript sin *framework* o uno ligero, para no añadir una cadena de compilación. − El audio viaja del navegador al backend (PCM de 100 ms, unos 32 kB/s): despreciable en `localhost`.
- **Se reconsideraría si:** se necesitara una aplicación instalable sin Docker; en ese caso se envolvería la misma interfaz con Tauri.

---

## ADR-006 · ASR en streaming: Whisper large-v3-turbo con LocalAgreement-2

- **Fecha:** 2026-12-17 · **Tarjeta:** 1.1 · **Requisitos:** RF-11 (transcripción en streaming con texto parcial y confirmado), RNF-04 (latencia media ≤ 3 s), RNF-07 (WER), RNF-15; ejecución local (privacidad).
- **Contexto:** hace falta transcribir en castellano mientras se habla, con texto parcial rápido y texto confirmado estable en menos de 3 s, en el equipo de referencia (RTX 2060 12 GB), compartiendo la GPU con la diarización y, más adelante, con el LLM. El audio va de estudio (E02) a grabaciones de campo con acento (E05) y videollamadas con una voz baja (E07).
- **Alternativas consideradas** (estado consultado el 17/12/2026):
  - **A.** Whisper large-v3-turbo + VAD por enunciado. Es la línea base «más simple».
  - **B.** Whisper + LocalAgreement-2 (Macháček et al., 2023), implementación propia sobre faster-whisper 1.2.1, en tres tamaños:
    - B1: turbo;
    - B2: small;
    - B3: large-v3.
  - **C.** Vosk 0.3.45 (Kaldi, CPU), en dos modelos:
    - C1: es-0.42;
    - C2: small-es-0.42.
  - Consideradas y no medidas:
    - SimulStreaming (AlignAtt): requiere Whisper en PyTorch;
    - Parakeet/Canary de NVIDIA: requieren NeMo y no tienen un modelo de streaming estable en castellano.
- **Criterios y pesos:**

  | Criterio | Peso |
  |---|---|
  | Calidad (WER) | 35 % |
  | Latencia media y p90 del texto confirmado, y existencia de texto parcial | 35 % |
  | Recursos (VRAM/RAM, RTF) | 15 % |
  | Instalación y mantenimiento | 10 % |
  | Licencia | 5 % |

  Todas las opciones son locales, gratuitas y con licencia abierta (MIT / Apache 2.0), así que coste y privacidad no las distinguen.
- **Comparativa** (E02 + E05 + E07, 40 min; detalle en `experimentos/2026-12-17_asr_y_diarizacion_streaming.md`):

| Criterio | A · VAD + turbo | B1 · LA2 turbo | B2 · LA2 small | B3 · LA2 large-v3 | C1 · Vosk es-0.42 | C2 · Vosk small | Fuente |
|---|---|---|---|---|---|---|---|
| WER global | **15,0 %** | 15,5 % (16,3 % en tiempo real) | 29,8 % | 26,2 % | 29,6 % | 40,4 % | secciones 2 y 4 |
| Latencia confirmada media / p90 (acelerado, por evento) | 5,11 / 11,0 s ❌ | **1,89 / 2,44 s** | 4,42 / 9,99 s ❌ | 30 / 54 s ❌ | 2,48 / 3,41 s | 1,13 / 1,42 s | secciones 2 y 4.1 |
| Latencia confirmada en tiempo real, por palabra (con diarización) | — | **2,56 / 3,74 s** ✅ | — | — | — | — | sección 4.2 |
| Texto parcial | No | Sí, 0,7 s | Sí, 3,0 s | Sí, 29 s | Sí, 0,1 s | Sí, 0,02 s | — |
| RTF de cómputo | 0,07 | 0,42 | 0,57 | 0,94 (no da abasto) | 0,24 (CPU) | 0,06 (CPU) | — |
| Memoria | 2,0 GB VRAM | 2,4 GB VRAM | 1,3 GB VRAM | 4,7 GB VRAM | 4,4 GB RAM | 0,9 GB RAM | — |
| Instalación | En la imagen (ADR-001) | Ídem | Ídem | Ídem | pip + modelo de 1,4 GB | pip + 39 MB | — |

- **Decisión:** se elige **B1, Whisper large-v3-turbo con LocalAgreement-2 sobre faster-whisper en GPU**, con paso de 1 s y búfer máximo de 15 s.
  - Es la única opción con una calidad cercana a la mejor (15,5 % frente a 15,0 %) que cumple RNF-04 también en tiempo real y junto a la diarización: 2,56 s de media por palabra.
  - Además, da texto parcial en menos de un segundo, que la línea base no tiene.
  - Lo que se sacrifica:
    - unas 6 veces más cómputo que la línea base, porque retranscribe el búfer cada segundo: RTF 0,42 frente a 0,07;
    - picos ocasionales de latencia, de hasta 16 s, en tramos largos donde dos hipótesis seguidas no coinciden.
- **Descartadas:**
  - **A:** incumple RNF-04 (5,1 s de media, 11 s de p90) y no da parcial. Se conserva en el banco como referencia de calidad.
  - **B2 y B3:**
    - small es peor y más lento;
    - large-v3 no cabe en tiempo real con este hardware (RTF 0,94; la cola crece).
  - **C1 y C2:** el doble de WER en el audio con acento y ruido, y C1 ocupa 4,4 GB de RAM.
  - El AGC no aporta al ASR (22,5 → 22,4 %), así que no se aplica a este motor por sí mismo. Se mantiene en la cadena porque mejora la diarización (ADR-007) y no perjudica al ASR (sección 4.2).
- **Consecuencias:**
  - El ASR ocupa ≈ 2,4 GB de VRAM y ≈ 42 % de la GPU. Para el LLM local (tarjeta 3.2) quedan ≈ 9 GB, pero hay que vigilar que su inferencia no retrase al ASR (RNF-05 lo protege a nivel de software, no de GPU).
  - El texto parcial puede cambiar; la interfaz debe distinguir parcial y confirmado.
  - Riesgo: las referencias se pre-anotaron con Whisper large-v3, lo que puede favorecer a la familia Whisper. Se midió el sesgo de anclaje en E05 (ver `dataset/REVISION_BORRADORES.md`) y Vosk sirve de contraste. La diferencia (×2 de WER) es demasiado grande para deberse solo al sesgo.
- **Umbral de RNF-07** (derivado de esta decisión): WER global ≤ 20 % en tiempo real sobre las referencias revisadas. Se mide 16,3 % en 3 fragmentos; queda margen para fragmentos difíciles como E07 (23,8 %).
- **Se reconsideraría si:**
  - con el LLM en marcha la latencia media pasa de 3 s: se probaría un paso de 0,5 s, un búfer más corto o SimulStreaming;
  - se dispone de una GPU con más memoria y cómputo: large-v3 en streaming podría mejorar el WER;
  - hay que funcionar sin GPU: en CPU, Vosk es-0.42 es la única opción medida que cumple la latencia, aunque con el doble de WER.
- **Referencias** (claves de `BIBLIOGRAFIA.md`):
  - Machacek2023, con el repositorio `ufal/whisper_streaming`;
  - Radford2023;
  - Machacek2025 (SimulStreaming);
  - Povey2011 (Kaldi/Vosk);
  - documentación de faster-whisper 1.2.1 y de Vosk (alphacephei.com/vosk).

---

## ADR-007 · Diarización en directo: verificación contra la huella del entrevistador

- **Fecha:** 2026-12-17 · **Tarjeta:** 1.2 · **Requisitos:** RF-12 (diarizar en directo distinguiendo entrevistador y entrevistado), RF-04 (huella de voz del entrevistador), RNF-08 (DER), RNF-15.
- **Contexto:** la aplicación necesita saber en directo **qué rol** habla, no solo separar voces. Las sugerencias son para el entrevistador y los resúmenes se hacen por rol. Las reglas basadas en el contenido no son fiables:
  - «quien más pregunta» falló en 4 de 10 fragmentos;
  - «quien menos habla» falla en E08 y E10, donde el entrevistador habla más.

  El entrevistador es siempre el usuario de la aplicación, así que puede registrar su voz antes de empezar.
- **Alternativas consideradas** (17/12/2026):
  - **A.** Verificación contra la huella del entrevistador (`huella`): implementación propia con *embeddings* WeSpeaker ResNet34 y Silero VAD; probada sin y con AGC.
  - **B.** Agrupamiento incremental sin registro previo (`agrupamiento`), con el enfoque de diart reimplementado. El rol se decide con la regla causal «habla menos».
  - **C.** pyannote community-1 offline, como cota superior: no es en directo.
  - Descartadas sin medir:
    - diart 0.9.2: exige numpy<2 y pyannote.audio<3.1, incompatible con el stack;
    - NVIDIA Streaming Sortformer: necesita una imagen con NeMo (~10 GB) y está entrenado mayoritariamente en inglés.
- **Criterios y pesos:**

  | Criterio | Peso |
  |---|---|
  | Acierto de rol | 35 % |
  | DER | 25 % |
  | Latencia | 20 % |
  | Recursos | 10 % |
  | Instalación | 10 % |

  Todas son locales y gratuitas.
- **Comparativa** (E02 + E05 + E07):

| Criterio | A · huella | A' · huella + AGC | B · agrupamiento | C · pyannote offline | Fuente |
|---|---|---|---|---|---|
| DER medio | 17,8 % | **16,6 %** | 17,5 % | 17,8 % | sección 3 |
| … de ello, confusión | 4,9 % | 4,1 % | 4,6 % | 2,3 % | sección 3 |
| Acierto de rol | 85,1 % | **86,4 %** | 80,0 % | 84,0 % | sección 3 |
| En tiempo real con el ASR (DER / rol) | — | **16,6 % / 86,4 %** | — | — | sección 4.2 |
| Latencia | 0,52 s | 0,52 s | 0,52 s | al final de la entrevista | — |
| RTF / VRAM | 0,02 / 0,5 GB | 0,02 / 0,5 GB | 0,02 / 0,5 GB | 0,04 / 2,8 GB | — |
| Necesita registrar la voz | Sí (15 s) | Sí | No | No | — |

- **Decisión:** se elige **A', verificación contra la huella del entrevistador con control automático de ganancia**: ventana de 1,5 s, paso de 0,5 s, umbral adaptativo y voto con 1 paso de adelanto.
  - Tiene el mejor DER y el mejor acierto de rol, por encima incluso de la cota offline, porque no depende de deducir el rol.
  - Da el rol con 0,5 s de retraso y apenas usa la GPU.
  - Lo que se sacrifica: el entrevistador tiene que grabar unos segundos de su voz al empezar. Si hay más de dos personas, todo lo que no es el entrevistador se etiqueta como entrevistado: no distingue un tercer hablante (OTRO).
- **Descartadas:**
  - **B:**
    - DER similar, pero 6 puntos menos de acierto de rol;
    - su regla de rol falla al principio de la entrevista y en las entrevistas donde el entrevistador habla más (E08 y E10).
  - **C:** no es en directo. Se usa para pre-anotar el dataset (1.7) y como cota en la evaluación.
- **Consecuencias:**
  - Hace falta el paso de registro de la huella en la interfaz (RF-04, tarjeta 2.2).
  - El error dominante es la voz no detectada (5-17 %), no la confusión entre hablantes. Mejorar el detector de voz, por ejemplo con el modelo de segmentación de pyannote, es la vía de mejora.
  - En el banco, la huella se toma de la propia grabación, lo que es algo optimista. Se comprobará con una huella grabada aparte en la prueba con usuarios.
- **Umbral de RNF-08** (derivado de esta decisión): DER medio ≤ 20 % y acierto de rol ≥ 80 % en directo sobre las referencias revisadas. Se miden 16,6 % y 86,4 % en 3 fragmentos.
- **Se reconsideraría si:**
  - las entrevistas tienen a menudo más de dos participantes: se combinaría la huella con agrupamiento para los demás;
  - la voz no detectada es inaceptable con los 10 fragmentos: se probaría Streaming Sortformer o la segmentación de pyannote en línea.
- **Referencias** (claves de `BIBLIOGRAFIA.md`):
  - Coria2021 (diart);
  - Medennikov2025 (Streaming Sortformer);
  - Wan2018 (verificación con *embeddings*);
  - Wang2023WeSpeaker;
  - Bredin_community1_2025;
  - Silero2024.

