# Tecnologías y dependencias

> Última actualización: 2026-12-14

Versiones exactas fijadas en `uv.lock` (núcleo) y `docker/requirements-ml.txt` + `docker/Dockerfile` (modelos). Las decisiones con alternativas están en `DECISIONES.md`. Pendientes de las comparativas: motor ASR (1.1), diarización (1.2), LLM y embeddings (3.2, 3.3).

## En uso
| Tecnología / Dependencia | Versión | Tipo | Para qué se usa | Introducida en | Justificación |
|---|---|---|---|---|---|
| Python | 3.12 | Lenguaje | Todo el sistema | 1.4 | ADR-002 |
| uv | 0.11 | Gestor de entorno y dependencias | Entorno reproducible con `uv.lock` (51 paquetes fijados) | 1.6 | Rápido y con fichero de bloqueo multiplataforma; sin alternativas relevantes que justifiquen ADR |
| SQLite + SQLAlchemy | 3.5x · 2.1.10 | Base de datos relacional + ORM | Esquema de entrevistas, segmentos, bloques, sugerencias, log y consentimientos | 1.6 | ADR-003 |
| sqlite-vec | 0.1.9 | Base vectorial (extensión de SQLite) | Almacén del RAG en el mismo fichero que los datos | 1.6 | ADR-004 · experimento 2026-12-14 |
| FastAPI + uvicorn[standard] | 0.168.0 · 0.57.0 | Servidor web y WebSocket | Interfaz web local y canal en tiempo real | 1.5 | ADR-005 · experimento 2026-12-14 |
| Pydantic | 2.14.4 | Validación de datos | Esquema versionado de mensajes del canal en tiempo real | 1.5 | Incluido con FastAPI |
| NumPy · soundfile | 2.5.5 · 0.14.0 | Librerías | Audio en memoria y lectura de WAV | 1.3 | — |
| jiwer | 4.0.0 | Librería de evaluación | Cálculo del WER | 1.3 | Implementación estándar y citada en la literatura |
| pyannote.metrics | 4.3.0 | Librería de evaluación | Cálculo del DER (collar 0,25 s) | 1.3 | Implementación de referencia de la comunidad (Bredin2017) |
| num2words | 0.5.14 | Librería | Normalización de cifras a palabras para el WER | 1.3 | — |
| pytest · pytest-asyncio · ruff · httpx | 9.2.0 · 1.5.0 · 0.17.7 · 0.29.0 | Desarrollo | Tests, análisis estático y formato | 1.6 | — |
| Mermaid | — | Diagramas como código | Diagramas de arquitectura y entidad-relación | 1.4 | Se versionan con el código y GitHub los muestra |
| FFmpeg | 4.4+ | Herramienta | Convertir los vídeos del dataset a WAV 16 kHz mono | 0.5 | — |
| Docker (Docker Desktop + WSL2 en Windows) + Compose | — | Plataforma de contenedores | Ejecutar el sistema con GPU sin depender de las DLL de Windows; `compose.yaml` con servicios `app` y `pruebas` | 0.3, 1.6 | ADR-001 |
| PyTorch + torchaudio | 2.11.0+cu128 | Framework | Base de faster-whisper y pyannote en la imagen Docker | 1.6 | Versión CUDA validada en la PoC 0.3 |
| faster-whisper (CTranslate2 4.9.3) | 1.2.1 | Librería / modelo de IA | Pre-anotación del dataset con large-v3 (1.7); candidato de la comparativa 1.1 | 1.7 | Mejor modelo offline disponible y distinto del de directo |
| pyannote.audio (community-1) | 4.2.0 | Librería / modelo de IA | Pre-anotación de hablantes (1.7); referencia superior de la comparativa 1.2 | 1.7 | experimento 2026-12-12 |
| Vosk (Kaldi) + vosk-model-es-0.42 / small-es-0.42 | 0.3.45 | Librería / modelo de IA (CPU) | Candidato de ASR en streaming de otra familia (comparativa 1.1) | 1.1 | Evaluado; ver ADR-006 |
| Silero VAD (incluido en faster-whisper) | faster-whisper 1.2.1 | Modelo de IA (ONNX, CPU) | Detección de voz en la línea base por enunciados y en la diarización en línea | 1.1, 1.2 | Ya incluido en una dependencia; < 1 ms por ventana |
| WeSpeaker ResNet34 (`pyannote/wespeaker-voxceleb-resnet34-LM`) | vía pyannote.audio 4.2.0 | Modelo de IA (GPU) | *Embeddings* de hablante para la huella del entrevistador y el agrupamiento en línea | 1.2 | El mismo extractor que usa pyannote community-1; ver ADR-007 |

## Solo prueba de concepto (`poc/`, no definitivas)
| Tecnología / Dependencia | Versión | Tipo | Para qué se usa | Introducida en | Justificación |
|---|---|---|---|---|---|
| Resemblyzer | 0.1.4 | Librería / modelo de IA (GE2E) | Embeddings de voz para diarización offline | 0.3 | Modelo incluido en el paquete; no necesita Hugging Face |
| PyTorch | 2.15 (CPU, entorno de Claude) · 2.11+cu128 (imagen Docker) | Framework | Dependencia de Resemblyzer, faster-whisper y pyannote | 0.3 | Versión CUDA fijada para que pip no la sustituya |
| scikit-learn | 1.x | Librería | Clustering de embeddings (Ward, K-means, espectral) | 0.3 | — |
| SciPy, NumPy, soundfile | — | Librerías | Suavizado de etiquetas y lectura de WAV | 0.3 | — |
| faster-whisper (CTranslate2 4.9.3) | 1.2.1 | Librería / modelo de IA | ASR offline en `poc_offline.py`; turbo en GPU: RTF 0,043 en el equipo de referencia | 0.3 | Candidato de la comparativa 1.1 |
| pyannote.audio (community-1) | 4.2.0 | Librería / modelo de IA | Diarización offline en `poc_offline.py`; RTF 0,034 en GPU, > 2,8 en CPU | 0.3 | Referencia de calidad para 1.2 |

## Descartadas / sustituidas
| Tecnología | Sustituida por | Motivo | Funcionalidad | ADR |
|---|---|---|---|---|
| Ejecución nativa en Windows (venv) | Contenedor Docker con GPU | Smart App Control bloquea las DLL de PyTorch (`WinError 4551`) | 0.3 Prueba de concepto | ADR-001 |
| Clustering aglomerativo con enlace medio y distancia coseno | Ward sobre embeddings normalizados | Aislaba ventanas atípicas como «segundo hablante» (reparto 99,9 % / 0,1 %) | 0.3 Prueba de concepto | — (ver experimento 2026-12-12) |

## Evaluadas y no elegidas (con ADR)
| Tecnología | Decisión | Motivo | ADR |
|---|---|---|---|
| Chroma 1.5.9, LanceDB 0.42.1 | Se usa sqlite-vec | Rendimiento suficiente en las tres; sqlite-vec unifica datos y vectores en un fichero con una sola dependencia | ADR-004 |
| PostgreSQL (pgvector), DuckDB | Se usa SQLite | Servicio adicional / orientación analítica sin ventaja para un solo usuario | ADR-003 |
| PySide6 6.12, Flet 1.1 | Se usa interfaz web | No encajan con el backend en Docker y el micrófono lo captura el navegador | ADR-005 |
| TypeScript, C# / .NET | Se usa Python | Sin acceso directo a los modelos de diarización ni a las métricas estándar | ADR-002 |
