# Evaluación · ASR `vosk-small-es-0.42` · diarizador `ninguno` · 2026-12-17T09:37:08

- **Fragmentos:** E02, E05, E07
- **Fuente:** acelerada (latencia simulada con cómputo), velocidad ×1.0, bloques de 100 ms
- **Equipo:** AMD Ryzen 5 5600X 6-Core Processor · NVIDIA GeForce RTX 2060 · RAM 15.6 GB · Docker: sí
- **Métricas:** WER con normalización v1; DER con collar de 0.25 s sin excluir solapes

## Resultado agregado

| WER global | DER medio | Acierto de rol | Latencia confirmado media / p90 | Latencia parcial | Latencia diarización | RTF cómputo ASR / diar. | VRAM (+MB) | RAM pico (MB) |
|---|---|---|---|---|---|---|---|---|
| 40.4 % | — | — | 1.13 / 1.42 s | 0.02 s | — s | 0.061 / — | 2 | 929 |

## Por fragmento

| Fragmento | Duración (excluida) | WER | S / B / I | DER | Confusión | Acierto de rol | Latencia media / p90 |
|---|---|---|---|---|---|---|---|
| E02 | 600 s (0 s) | 30.4 % | 216 / 99 / 135 | — | — | — | 1.12 / 1.41 s |
| E05 | 900 s (0 s) | 44.1 % | 577 / 519 / 90 | — | — | — | 1.10 / 1.42 s |
| E07 | 900 s (262 s) | 44.0 % | 270 / 278 / 48 | — | — | — | 1.16 / 1.44 s |

Datos completos en `informe.json`. El texto transcrito de cada fragmento se guarda fuera del repositorio, en `/datos/evaluaciones/2026-12-17_093708_vosk-small-es-0.42_ninguno`.
