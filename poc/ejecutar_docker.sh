#!/usr/bin/env bash
# PoC 0.3 en Docker (Linux/macOS). Equivalente a EJECUTAR_POC_DOCKER.bat.
set -u
cd "$(dirname "$0")"
IMAGEN=tfg-poc:0.3
SALIDA="$PWD/resultados_poc"; mkdir -p "$SALIDA"
AUDIO="$(cd ../../../datos/audio && pwd)"
docker build -t "$IMAGEN" -f docker/Dockerfile . || exit 1
GPU=0
docker run --rm --gpus all "$IMAGEN" comprobar gpu 2>/dev/null | tee /dev/stderr | grep -q "CUDA disponible: True" && GPU=1
if [ -z "${HF_TOKEN:-}" ]; then read -rsp "Token de Hugging Face: " HF_TOKEN; echo; export HF_TOKEN; fi
docker run --rm -e HF_TOKEN "$IMAGEN" comprobar token || exit 1
COMUNES=(run --rm -e HF_TOKEN -v "$AUDIO:/datos/audio:ro" -v "$SALIDA:/salida" -v tfg-modelos:/modelos)
pasada() { docker "${COMUNES[@]}" $3 "$IMAGEN" /datos/audio/E02_kaseo_moya.wav --modelo "$2" --dispositivo "$4" --salida "/salida/$1"; }
if [ $GPU = 1 ]; then pasada gpu_turbo turbo "--gpus all" cuda; pasada gpu_small small "--gpus all" cuda; fi
pasada cpu_small small "" cpu
echo "Listo. Resultados en $SALIDA"
