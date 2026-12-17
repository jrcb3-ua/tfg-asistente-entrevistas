# Prueba de concepto offline (tarjeta 0.3)

Objetivo: comprobar **en tu propio equipo** que se puede transcribir y diarizar una entrevista grabada con modelos locales, y medir cuánto tarda. Este código es desechable: el código definitivo empieza en la tarjeta 1.6.

Hay dos scripts:

| Script | Qué hace | ¿Necesita Hugging Face? | Estado |
|---|---|---|---|
| `poc_diarizacion_resemblyzer.py` | Solo diarización (quién habla cuándo) con Resemblyzer | No | Ejecutado el 12/12/2026 (resultados en `docs/tfg/experimentos/poc_0.3/`) |
| `poc_offline.py` | Transcripción (faster-whisper) + diarización (pyannote community-1) + unión de ambos | Sí (para descargar modelos) | **Pendiente de que lo ejecutes tú** |

El segundo no se pudo ejecutar desde el entorno de Claude porque allí no hay acceso a Hugging Face, de donde se descargan los modelos de Whisper y pyannote. En tu equipo funciona sin problema.

## Forma recomendada: Docker (`poc/ejecutar_docker.ps1`)

En Windows 11 con **Control inteligente de aplicaciones** (Smart App Control) activo, las DLL de PyTorch con CUDA se bloquean (`WinError 4551`) y no se pueden añadir excepciones. Por eso la PoC se ejecuta en un contenedor Linux, que funciona igual en Windows (Docker Desktop + WSL2), Linux y macOS sin tocar la configuración del sistema.

Requisitos: Docker Desktop en marcha y, para usar la GPU, el controlador NVIDIA de Windows (Docker Desktop la expone al contenedor con `--gpus all`).

Ejecuta `powershell -ExecutionPolicy Bypass -File poc\ejecutar_docker.ps1` (en Linux/macOS: `./ejecutar_docker.sh`). El script:

1. Comprueba que Docker responde (si no, intenta abrir Docker Desktop).
2. Construye la imagen `tfg-poc:0.3` (`docker/Dockerfile`): Python 3.12, FFmpeg, PyTorch 2.11 con CUDA 12.8, faster-whisper y pyannote.audio. La primera vez descarga unos 4-5 GB.
3. Comprueba si la GPU es visible dentro del contenedor.
4. **Pide el token de Hugging Face** (no se guarda en disco; se pasa al contenedor como variable de entorno) y comprueba el acceso a community-1.
5. Ejecuta tres pasadas sobre `E02_kaseo_moya.wav` para comparar GPU y CPU: `gpu_turbo`, `gpu_small` y `cpu_small` (sin GPU, solo `cpu_small`). Cada una deja sus resultados en `resultados_poc/<pasada>/`.

Los modelos descargados se guardan en el volumen Docker `tfg-modelos`, así que las siguientes ejecuciones no los vuelven a descargar. Todo queda registrado en `resultados_poc/log_docker.txt`.

## Alternativa nativa en Windows (`poc/instalar_y_ejecutar.ps1`)

Solo funciona si Smart App Control está desactivado. Crea `.venv`, instala PyTorch con CUDA y las dependencias y ejecuta la PoC. Registro en `resultados_poc/log_instalacion.txt`.

> `resemblyzer` ya no está en `requirements-poc.txt`: arrastra `webrtcvad`, que en Windows con Python 3.13 necesita compilarse con Visual C++ Build Tools. Solo lo usa `poc_diarizacion_resemblyzer.py` y está en `requirements-resemblyzer.txt`.

## Forma manual: `poc_offline.py` en Windows (≈ 15 minutos)

1. **Python 3.10, 3.11 o 3.12** instalado (`python --version` en una terminal).
2. Abre una terminal en esta carpeta (`D:\TFG\proyecto\tfg-asistente-entrevistas\poc`) y crea un entorno virtual:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements-poc.txt
   ```
   Si tienes **GPU NVIDIA**, instala antes PyTorch con CUDA siguiendo las instrucciones de https://pytorch.org/get-started/locally/ (elige Windows, pip, CUDA). Sin GPU funciona igual, pero más lento.
3. **Token de Hugging Face** (gratis):
   - Crea una cuenta en https://huggingface.co y un token de lectura en https://huggingface.co/settings/tokens
   - Entra en https://huggingface.co/pyannote/speaker-diarization-community-1 y acepta las condiciones de uso.
   - En la terminal: `set HF_TOKEN=tu_token` (solo dura mientras la terminal esté abierta; no lo guardes en el repositorio).
4. Ejecuta sobre una entrevista del dataset:
   ```
   python poc_offline.py D:\TFG\datos\audio\E02_kaseo_moya.wav --modelo small --salida resultados_poc
   ```
   - Con GPU puedes probar `--modelo large-v3` o `--modelo turbo`.
   - La primera vez tarda más porque descarga los modelos.
5. Mira `resultados_poc\E02_kaseo_moya_transcripcion.txt` y comprueba a ojo que el texto y los hablantes tienen sentido.
6. Pásame el fichero `resultados_poc\E02_kaseo_moya_metricas.json`: con él completo el informe del experimento (hardware, RTF) y la tarjeta 0.3.

> La carpeta `resultados_poc/` y `.venv/` están en `.gitignore`: no se suben al repositorio.

## Problemas típicos en Windows

| Síntoma | Solución |
|---|---|
| `WinError 4551: Una directiva de Control de aplicaciones bloqueó este archivo` | Smart App Control. Usa la versión Docker. |
| `Microsoft Visual C++ 14.0 or greater is required` (webrtcvad) | Viene de `resemblyzer`; ya no forma parte de `requirements-poc.txt`. |
| `Could not load library cudnn…` | Instala PyTorch con la versión de CUDA indicada en pytorch.org, o usa `--dispositivo cpu`. |
| `401 Unauthorized` al descargar pyannote | No has aceptado las condiciones del modelo o `HF_TOKEN` no está definido en esa terminal. |
| Va muy lento en CPU | Usa `--modelo base` o `--modelo small`; los modelos grandes en CPU pueden tardar más que el propio audio. |
