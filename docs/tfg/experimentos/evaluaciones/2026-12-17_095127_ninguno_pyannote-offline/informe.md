# Evaluación · ASR `ninguno` · diarizador `pyannote-offline` · 2026-12-17T09:51:27

- **Fragmentos:** E02, E05, E07
- **Fuente:** acelerada (latencia simulada con cómputo), velocidad ×1.0, bloques de 100 ms
- **Equipo:** AMD Ryzen 5 5600X 6-Core Processor · NVIDIA GeForce RTX 2060 · RAM 15.6 GB · Docker: sí
- **Métricas:** WER con normalización v1; DER con collar de 0.25 s sin excluir solapes

## Resultado agregado

| WER global | DER medio | Acierto de rol | Latencia confirmado media / p90 | Latencia parcial | Latencia diarización | RTF cómputo ASR / diar. | VRAM (+MB) | RAM pico (MB) |
|---|---|---|---|---|---|---|---|---|
| — | 17.8 % | 84.0 % | — / — s | — s | 437.23 s | — / 0.036 | 2835 | 2204 |

## Por fragmento

| Fragmento | Duración (excluida) | WER | S / B / I | DER | Confusión | Acierto de rol | Latencia media / p90 |
|---|---|---|---|---|---|---|---|
| E02 | 600 s (0 s) | — | — / — / — | 9.5 % | 1.6 % | 93.2 % | — / — s |
| E05 | 900 s (0 s) | — | — / — / — | 17.1 % | 4.1 % | 85.3 % | — / — s |
| E07 | 900 s (262 s) | — | — / — / — | 26.9 % | 1.3 % | 73.6 % | — / — s |

Datos completos en `informe.json`. El texto transcrito de cada fragmento se guarda fuera del repositorio, en `/datos/evaluaciones/2026-12-17_095127_ninguno_pyannote-offline`.
