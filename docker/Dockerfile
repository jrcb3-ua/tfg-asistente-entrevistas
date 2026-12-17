# Imagen del asistente (tarjeta 1.6, ADR-001): Python 3.12 + dependencias fijadas (uv.lock)
# + PyTorch 2.11 con CUDA 12.8, faster-whisper y pyannote (docker/requirements-ml.txt).
# Construcción: docker compose build   ·   Tests: docker compose run --rm pruebas
FROM python:3.12-slim

ARG INSTALAR_ML=1
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PYTHONIOENCODING=utf-8 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=0 \
    PATH=/opt/venv/bin:$PATH \
    HF_HOME=/modelos \
    ASISTENTE_DATOS=/datos

RUN apt-get update \
 && apt-get install -y --no-install-recommends ffmpeg \
 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir "uv>=0.11,<0.12"

WORKDIR /app
# 1) Dependencias fijadas en uv.lock (núcleo + desarrollo), sin el propio proyecto.
COPY pyproject.toml uv.lock .python-version README.md ./
RUN uv sync --frozen --no-install-project --group dev

# 2) Modelos: PyTorch con CUDA fijado junto al resto en un solo comando de pip.
COPY docker/requirements-ml.txt docker/
RUN if [ "$INSTALAR_ML" = "1" ]; then \
      uv pip install --python /opt/venv pip \
   && /opt/venv/bin/pip install --no-cache-dir \
        "torch==2.11.0+cu128" "torchaudio==2.11.0+cu128" -r docker/requirements-ml.txt \
        --extra-index-url https://download.pytorch.org/whl/cu128 ; \
    fi

# 3) El proyecto, en modo editable (compose monta src/ para no reconstruir al cambiar código).
COPY src ./src
COPY tests ./tests
RUN uv pip install --python /opt/venv --no-deps -e .

# faster-whisper (CTranslate2) busca cuBLAS y cuDNN en las librerías de NVIDIA que instala PyTorch.
COPY docker/entrypoint.sh /usr/local/bin/entrypoint.sh
RUN sed -i 's/\r$//' /usr/local/bin/entrypoint.sh && chmod +x /usr/local/bin/entrypoint.sh
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["asistente", "info"]
