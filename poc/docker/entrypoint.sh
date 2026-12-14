#!/usr/bin/env bash
# faster-whisper (CTranslate2) necesita localizar cuBLAS y cuDNN; vienen como paquetes pip de PyTorch.
set -e
LIBS=$(python - <<'EOF' 2>/dev/null || true
import os
try:
    import nvidia.cublas.lib, nvidia.cudnn.lib
    print(os.path.dirname(nvidia.cublas.lib.__file__) + ":" + os.path.dirname(nvidia.cudnn.lib.__file__))
except Exception:
    pass
EOF
)
[ -n "$LIBS" ] && export LD_LIBRARY_PATH="$LIBS:${LD_LIBRARY_PATH:-}"
if [ "$1" = "comprobar" ]; then shift; exec python /app/comprobar.py "$@"; fi
exec python /app/poc_offline.py "$@"
