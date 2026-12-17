#!/usr/bin/env bash
# Añade a LD_LIBRARY_PATH las librerías cuBLAS/cuDNN de los paquetes pip de NVIDIA (para CTranslate2).
# Se buscan por nombre de fichero porque la estructura de carpetas de esos paquetes cambia entre
# versiones de PyTorch (en la reconstrucción del 17/12 dejó de existir nvidia.cublas.lib).
set -e
LIBS=$(find /opt/venv/lib -name 'libcublas.so.12*' -o -name 'libcudnn.so.9*' 2>/dev/null \
       | xargs -r -n1 dirname | sort -u | paste -sd: -)
[ -n "$LIBS" ] && export LD_LIBRARY_PATH="$LIBS:${LD_LIBRARY_PATH:-}"
exec "$@"
