# Imagen de la prueba de concepto (tarjeta 0.3): faster-whisper + pyannote community-1.
# Funciona igual en Windows (Docker Desktop + WSL2), Linux y macOS. Con GPU NVIDIA usa CUDA;
# sin ella, CPU. Evita depender de las DLL de Windows (bloqueadas por Smart App Control).
FROM python:3.12-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PIP_NO_CACHE_DIR=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONIOENCODING=utf-8 \
    HF_HOME=/modelos

RUN apt-get update \
 && apt-get install -y --no-install-recommends ffmpeg \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements-poc.txt .
# PyTorch con CUDA 12.8 fijado en el MISMO comando que el resto: si no, pip lo sustituye por
# otra version al resolver pyannote (problema observado el 14/12/2026).
RUN pip install "torch==2.11.0+cu128" "torchaudio==2.11.0+cu128" -r requirements-poc.txt \
        --extra-index-url https://download.pytorch.org/whl/cu128

COPY poc_offline.py docker/entrypoint.sh docker/comprobar.py ./
RUN sed -i 's/\r$//' entrypoint.sh

ENTRYPOINT ["bash", "/app/entrypoint.sh"]
