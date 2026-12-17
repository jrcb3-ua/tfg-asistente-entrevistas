# Experimento · Prueba de concepto offline (ASR + diarización) · 2026-12-12

- **Objetivo:** comprobar la viabilidad de transcribir y diarizar entrevistas en local antes de diseñar la arquitectura (tarjeta 0.3). Sirve de punto de partida para las comparativas 1.1 (ASR) y 1.2 (diarización).
- **Estado:** parte de diarización **ejecutada**; parte de transcripción **pendiente de ejecutar en el equipo del usuario** (ver «Limitaciones»).

## Datos

Fragmentos E01, E02 y E03 del dataset (ver `dataset/CATALOGO.md`), convertidos a WAV 16 kHz mono:

| ID | Duración | Contenido |
|---|---|---|
| E01 | 13:07 | Ricardo Moya entrevista a Alberto Núñez Feijóo (videopodcast) |
| E02 | 9:59 | Ricardo Moya entrevista a Kase.O (videopodcast) |
| E03 | 13:17 | Entrevista a un experto sobre la «teoría del internet muerto» |

## Parte A · Diarización con Resemblyzer (ejecutada)

- **Hardware:** entorno en la nube de Claude, CPU Intel Xeon 2,1 GHz, 2 núcleos, 7 GB de RAM, sin GPU. Linux.
- **Software:** Python 3, Resemblyzer 0.1.4 (codificador GE2E incluido en el paquete), PyTorch 2.15 (CPU), scikit-learn.
- **Procedimiento:** embeddings de voz en ventanas de 1,6 s cada 0,25 s → clustering en 2 hablantes → suavizado (mediana de 7 ventanas) → turnos en RTTM.
- **Comando para reproducir:**
  `python poc/poc_diarizacion_resemblyzer.py D:\TFG\datos\audio\E0*.wav --salida docs/tfg/experimentos/poc_0.3`

### Resultados

| ID | Turnos detectados | Reparto de voz (hablante mayoritario / minoritario) | Tiempo de proceso | RTF |
|---|---|---|---|---|
| E01 | 32 | 83,5 % / 16,5 % | 10,1 s | 0,013 |
| E02 | 43 | 69,6 % / 30,4 % | 7,1 s | 0,012 |
| E03 | 27 | 84,1 % / 15,9 % | 10,2 s | 0,013 |

RTF (*real-time factor*) = tiempo de proceso / duración del audio. Un RTF de 0,013 significa que 13 minutos de audio se procesan en unos 10 segundos: unas 80 veces más rápido que el tiempo real, en CPU.

**Estabilidad del agrupamiento.** Se compararon tres algoritmos de clustering sobre los mismos embeddings. El porcentaje de ventanas con la misma etiqueta fue:

| ID | Ward vs. K-means | Ward vs. espectral | K-means vs. espectral |
|---|---|---|---|
| E01 | 98,4 % | 97,8 % | 99,0 % |
| E02 | 94,1 % | 92,9 % | 98,6 % |
| E03 | 97,4 % | 98,5 % | 98,7 % |

Que tres métodos distintos coincidan en más del 93 % indica que los audios tienen una estructura clara de dos voces y que los embeddings las separan bien.

### Problema encontrado → solución
- **Problema:** la primera versión usaba clustering aglomerativo con enlace medio y distancia coseno, y devolvía un reparto absurdo (99,9 % / 0,1 %): aislaba unas pocas ventanas atípicas como «segundo hablante».
- **Causa:** el enlace medio es sensible a valores atípicos (risas, ruidos, música); el último paso de fusión separa el outlier en lugar de las dos voces.
- **Solución:** normalizar los embeddings y usar enlace de Ward, que minimiza la varianza dentro de cada grupo. Resultado coherente y estable (tabla anterior).

### Lo que esta parte NO demuestra
- **No hay DER todavía:** faltan las referencias corregidas a mano (tarjeta 1.7). El reparto de voz es plausible (el entrevistado habla más que el entrevistador), pero no es una medida de calidad.
- **Es offline:** se procesa el audio completo de una vez. La diarización en directo se compara en la tarjeta 1.2 (diart, Streaming Sortformer y verificación con la huella de voz del entrevistador, que es un enfoque muy cercano a este).

## Parte B · Transcripción + diarización con faster-whisper y pyannote (ejecutada en Docker, 14/12/2026)

- **Script:** `poc/poc_offline.py` (instrucciones paso a paso en `poc/README.md`).
- **Por qué está pendiente:** el entorno de Claude no tiene acceso a Hugging Face, de donde se descargan los pesos de Whisper y de pyannote. No es un problema del proyecto: en el equipo del usuario se descargan automáticamente.
- **Qué falta anotar aquí cuando se ejecute:** hardware real (CPU, GPU, VRAM, RAM), modelo de Whisper usado, RTF de ASR y de diarización, y una valoración cualitativa de la transcripción.

| Campo | Valor |
|---|---|
| Hardware | _pendiente_ |
| Modelo Whisper | _pendiente_ |
| RTF ASR | _pendiente_ |
| RTF diarización | _pendiente_ |
| Observaciones | _pendiente_ |

### Incidencias en el equipo de referencia (14/12/2026)

Equipo de referencia: Windows 11 · CPU **AMD Ryzen 5 5600X** (6 núcleos / 12 hilos) · GPU **NVIDIA GeForce RTX 2060 (12 GB)** · 16 GB de RAM · Docker Desktop con WSL2.

| # | Problema | Causa | Solución |
|---|---|---|---|
| 1 | `pip install` falla compilando `webrtcvad` («Microsoft Visual C++ 14.0 or greater is required») | `resemblyzer` depende de `webrtcvad`, sin rueda precompilada para Python 3.13 en Windows | `resemblyzer` sale de `requirements-poc.txt` a `requirements-resemblyzer.txt` (solo lo usa la Parte A) |
| 2 | PyTorch con CUDA instalado se sustituye por una versión más nueva solo-CPU (2.15) y queda descompensado con torchaudio 2.11+cu128 | Al resolver `pyannote.audio`, pip elige la última versión de PyTorch de PyPI | Instalar PyTorch y el resto en un solo comando, fijando `torch==2.11.0+cu128` |
| 3 | `import torch` falla: `WinError 4551 · Una directiva de Control de aplicaciones bloqueó este archivo` (`caffe2_nvrtc.dll`) | **Smart App Control** de Windows 11 bloquea DLL sin firma reconocida; no admite excepciones y desactivarlo es irreversible sin reinstalar Windows | Ejecutar los modelos en un **contenedor Docker con GPU** (ADR-001): `poc/poc/ejecutar_docker.ps1` |
| 4 | faster-whisper falla al abrir el WAV: `open() got an unexpected keyword argument 'metadata_errors'` | PyAV 19 eliminó ese argumento y faster-whisper 1.2.1 aún lo usa | Pasar a Whisper el audio ya cargado con `soundfile` (igual que a pyannote), sin PyAV |

### Diferencia GPU / CPU según la bibliografía

Pruebas de referencia de faster-whisper (13 min de audio; GPU RTX 3070 Ti, CPU i7-12700K con 8 hilos):

| Modelo | Dispositivo | Precisión | Tiempo | RTF aprox. |
|---|---|---|---|---|
| large-v2 | GPU | fp16 | 1 min 03 s | 0,08 |
| large-v2 | GPU | int8, lote 8 | 16 s | 0,02 |
| small | CPU | int8 | 1 min 42 s | 0,13 |
| small | CPU | int8, lote 8 | 51 s | 0,07 |

Lectura: en CPU solo es asumible un modelo pequeño (small), que comete bastantes más errores que large/turbo; un modelo grande en CPU queda cerca o por encima de tiempo real. En directo el coste se multiplica porque Whisper-Streaming re-decodifica el búfer cada ~1 s, y el LLM local (Ollama) también comparte el equipo. Conclusión: la GPU **sí marca una diferencia decisiva** para cumplir latencia ≤ 3 s con calidad aceptable. Se confirma con medidas propias en las tres pasadas de abajo.

Fuente: README de faster-whisper (SYSTRAN), sección *Benchmark*.

### Resultados medidos (Docker, audio E02, 599,6 s)

| Pasada | Modelo Whisper | Dispositivo | Carga modelos (Whisper / pyannote) | Tiempo ASR | RTF ASR | Tiempo diarización | RTF diarización | RTF total |
|---|---|---|---|---|---|---|---|---|
| gpu_turbo | turbo (large-v3-turbo), fp16 | CUDA | 5,2 s / 6,6 s | 25,9 s | **0,043** | 20,2 s | **0,034** | **0,077** |
| gpu_small | small, fp16 | CUDA | 2,0 s / 1,6 s | 30,2 s | 0,050 | 20,2 s | 0,034 | 0,084 |
| cpu_small | small, int8 | CPU (12 hilos) | — | 122,5 s | 0,204 | > 28 min (no terminó en la ventana de observación) | **> 2,8** | > 3 |

Ficheros: `poc/resultados_poc/<pasada>/` (transcripción, segmentos, RTTM y métricas; fuera del repositorio).

**Lectura de los resultados**

1. **La GPU es imprescindible para la diarización con pyannote:** en GPU tarda 20 s para 10 min de audio; en CPU, más de 28 min (más lento que el propio audio). En directo, pyannote en CPU es inviable en este equipo.
2. **Para el ASR, la GPU es unas 5 veces más rápida** con el mismo modelo (small: 30 s frente a 122 s), y permite usar *turbo* sin coste extra: en la RTX 2060, turbo es incluso algo más rápido que small, porque su decodificador es muy ligero.
3. **Calidad (revisión cualitativa del primer minuto):** turbo transcribe mejor que small. Ejemplos: «como soy un equidistante» (turbo, correcto) frente a «como soy único y distante» (small); «¿qué haces si pasara esto?» frente a «¿qué hace si pasará esto?». El WER se medirá en la tarjeta 5.x con transcripciones de referencia.
4. **Alineación texto-hablante:** el reparto palabra a palabra produce fragmentos de una o dos palabras en los cambios de turno y algunas palabras sin hablante (`DESCONOCIDO`) en zonas de solape o silencio. Es un punto a mejorar en 1.2/1.3 (p. ej. asignar por segmento de Whisper y no por palabra, o tolerancia temporal).
5. **Margen para el directo:** RTF total de 0,077 en GPU deja más de un 90 % del tiempo libre para el procesamiento en streaming (re-decodificación cada ~1 s) y para el LLM, lo que hace plausible el objetivo de latencia ≤ 3 s.

## Conclusiones
1. La diarización por embeddings es viable incluso sin GPU con un modelo ligero (Resemblyzer, RTF ≈ 0,013), pero la referencia de calidad (pyannote community-1) **necesita GPU** (RTF 0,034 frente a > 2,8 en CPU).
2. En el equipo de referencia, faster-whisper *turbo* en GPU transcribe 10 min en 26 s (RTF 0,043) con mejor calidad que *small*: es el candidato de partida para la comparativa de la tarjeta 1.1.
3. La ejecución en Docker con GPU (ADR-001) funciona en Windows sin tocar la seguridad del sistema y es portable a Linux y macOS.
4. La verificación con huella de voz del entrevistador propuesta para 1.2 sigue teniendo una base sólida; la alineación palabra-hablante necesita refinarse.
