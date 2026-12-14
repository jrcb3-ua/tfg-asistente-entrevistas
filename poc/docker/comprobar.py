"""Comprobaciones previas dentro del contenedor: GPU y token de Hugging Face."""
import os
import sys


def gpu() -> int:
    import torch
    print("torch", torch.__version__, "| CUDA disponible:", torch.cuda.is_available())
    if torch.cuda.is_available():
        print("GPU:", torch.cuda.get_device_name(0))
        x = torch.ones(1024, 1024, device="cuda")
        print("Prueba de calculo en GPU:", float((x @ x).sum()) > 0)
    try:
        import ctranslate2
        print("CTranslate2", ctranslate2.__version__, "| GPUs visibles:", ctranslate2.get_cuda_device_count())
    except Exception as e:  # noqa: BLE001
        print("CTranslate2 sin GPU:", e)
    return 0


def token() -> int:
    from huggingface_hub import auth_check, whoami
    t = os.environ.get("HF_TOKEN")
    if not t:
        print("Falta HF_TOKEN"); return 2
    try:
        print("Token valido para el usuario:", whoami(token=t)["name"])
    except Exception as e:  # noqa: BLE001
        print("TOKEN NO VALIDO:", e); return 2
    try:
        auth_check("pyannote/speaker-diarization-community-1", token=t)
        print("Acceso al modelo pyannote community-1: OK")
    except Exception as e:  # noqa: BLE001
        print("SIN ACCESO AL MODELO (acepta las condiciones en la web):", type(e).__name__); return 3
    return 0


if __name__ == "__main__":
    sys.exit({"gpu": gpu, "token": token}[sys.argv[1]]())
