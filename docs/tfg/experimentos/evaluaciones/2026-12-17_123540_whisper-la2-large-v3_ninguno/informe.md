# Evaluación · ASR `whisper-la2-large-v3` · diarizador `ninguno` · 2026-12-17T12:35:40

- **Fragmentos:** E02, E05, E07
- **Fuente:** acelerada (latencia simulada con cómputo), velocidad ×1.0, bloques de 100 ms
- **Equipo:** AMD Ryzen 5 5600X 6-Core Processor · NVIDIA GeForce RTX 2060 · RAM 15.6 GB · Docker: sí
- **Métricas:** WER con normalización v1; DER con collar de 0.25 s sin excluir solapes

## Resultado agregado

| WER global | DER medio | Acierto de rol | Latencia confirmado media / p90 | Latencia parcial | Latencia diarización | RTF cómputo ASR / diar. | VRAM (+MB) | RAM pico (MB) |
|---|---|---|---|---|---|---|---|---|
| 26.2 % | — | — | 30.01 / 53.87 s | 29.08 s | — s | 0.943 / — | 4674 | 3795 |

## Por fragmento

| Fragmento | Duración (excluida) | WER | S / B / I | DER | Confusión | Acierto de rol | Latencia media / p90 |
|---|---|---|---|---|---|---|---|
| E02 | 600 s (0 s) | 23.7 % | 64 / 250 / 37 | — | — | — | 7.38 / 17.00 s |
| E05 | 900 s (0 s) | 24.8 % | 166 / 436 / 65 | — | — | — | 18.05 / 42.09 s |
| E07 | 900 s (262 s) | 31.9 % | 104 / 284 / 44 | — | — | — | 64.59 / 102.51 s |

Datos completos en `informe.json`. El texto transcrito de cada fragmento se guarda fuera del repositorio, en `/datos/evaluaciones/2026-12-17_123540_whisper-la2-large-v3_ninguno`.
