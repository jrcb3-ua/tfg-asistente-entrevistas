# Evaluación · ASR `vosk-es-0.42` · diarizador `ninguno` · 2026-12-17T09:47:25

- **Fragmentos:** E02, E05, E07
- **Fuente:** acelerada (latencia simulada con cómputo), velocidad ×1.0, bloques de 100 ms
- **Equipo:** AMD Ryzen 5 5600X 6-Core Processor · NVIDIA GeForce RTX 2060 · RAM 15.6 GB · Docker: sí
- **Métricas:** WER con normalización v1; DER con collar de 0.25 s sin excluir solapes

## Resultado agregado

| WER global | DER medio | Acierto de rol | Latencia confirmado media / p90 | Latencia parcial | Latencia diarización | RTF cómputo ASR / diar. | VRAM (+MB) | RAM pico (MB) |
|---|---|---|---|---|---|---|---|---|
| 29.6 % | — | — | 2.48 / 3.41 s | 0.09 s | — s | 0.235 / — | 73 | 4431 |

## Por fragmento

| Fragmento | Duración (excluida) | WER | S / B / I | DER | Confusión | Acierto de rol | Latencia media / p90 |
|---|---|---|---|---|---|---|---|
| E02 | 600 s (0 s) | 21.1 % | 134 / 58 / 120 | — | — | — | 2.40 / 3.08 s |
| E05 | 900 s (0 s) | 32.7 % | 432 / 353 / 95 | — | — | — | 2.72 / 4.12 s |
| E07 | 900 s (262 s) | 32.8 % | 179 / 174 / 92 | — | — | — | 2.31 / 3.03 s |

Datos completos en `informe.json`. El texto transcrito de cada fragmento se guarda fuera del repositorio, en `/datos/evaluaciones/2026-12-17_094725_vosk-es-0.42_ninguno`.
