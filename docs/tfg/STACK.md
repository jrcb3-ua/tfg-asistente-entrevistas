# Tecnologías y dependencias

> Última actualización: 2026-12-14

El stack definitivo se decide en el Sprint 1 con las comparativas de `DECISIONES.md`. Por ahora solo hay herramientas de la prueba de concepto (tarjeta 0.3), que **no** forman parte del producto final.

## En uso
| Tecnología / Dependencia | Versión | Tipo | Para qué se usa | Introducida en | Justificación |
|---|---|---|---|---|---|
| Python | 3.10+ | Lenguaje | Prueba de concepto | 0.3 | Pendiente de ADR en 1.4 (recomendado por el enunciado) |
| FFmpeg | 4.4+ | Herramienta | Convertir los vídeos del dataset a WAV 16 kHz mono | 0.5 | — |
| Docker (Docker Desktop + WSL2 en Windows) | — | Plataforma de contenedores | Ejecutar los modelos con GPU sin depender de las DLL de Windows | 0.3 | ADR-001 |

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
