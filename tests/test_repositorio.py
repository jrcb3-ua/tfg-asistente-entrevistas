"""RNF-12: los datos sensibles y los secretos no entran en el repositorio."""

from __future__ import annotations

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def test_gitignore_excluye_datos_modelos_y_secretos():
    reglas = set((RAIZ / ".gitignore").read_text(encoding="utf-8").split())
    for patron in (
        "datos/",
        "*.wav",
        "*.mp4",
        "*.webm",
        "*.db",
        "*.gguf",
        "*.pt",
        ".env",
        "hf_token*",
        "resultados_poc/",
    ):
        assert patron in reglas, patron


def test_no_hay_tokens_en_el_codigo():
    token_hf = re.compile(r"hf_[A-Za-z0-9]{30,}")
    for ruta in [
        *RAIZ.glob("src/**/*.py"),
        *RAIZ.glob("*.yaml"),
        *RAIZ.glob("docker/*"),
        *RAIZ.glob("scripts/**/*"),
    ]:
        if ruta.is_file():
            assert not token_hf.search(ruta.read_text(encoding="utf-8", errors="ignore")), ruta
