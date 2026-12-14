# Herramienta del dataset (tarjeta 0.5): buscar y descargar el audio de vídeos con yt-dlp.
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends nodejs ffmpeg && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir -U "yt-dlp[default]"
COPY youtube.py /app/youtube.py
ENTRYPOINT ["python", "/app/youtube.py"]
