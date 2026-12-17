# Evaluación · ASR `whisper-la2-turbo` · diarizador `ninguno` · 2026-12-17T11:33:40

- **Fragmentos:** E02, E05, E07
- **Fuente:** acelerada (latencia simulada con cómputo), velocidad ×1.0, bloques de 100 ms
- **Equipo:** AMD Ryzen 5 5600X 6-Core Processor · NVIDIA GeForce RTX 2060 · RAM 15.6 GB · Docker: sí
- **Métricas:** WER con normalización v1; DER con collar de 0.25 s sin excluir solapes

## Resultado agregado

| WER global | DER medio | Acierto de rol | Latencia confirmado media / p90 | Latencia parcial | Latencia diarización | RTF cómputo ASR / diar. | VRAM (+MB) | RAM pico (MB) |
|---|---|---|---|---|---|---|---|---|
| 22.5 % | — | — | 2.14 / 3.32 s | 0.89 s | — s | 0.426 / — | 2390 | 2393 |

## Por fragmento

| Fragmento | Duración (excluida) | WER | S / B / I | DER | Confusión | Acierto de rol | Latencia media / p90 |
|---|---|---|---|---|---|---|---|
| E02 | 600 s (0 s) | 15.3 % | 32 / 145 / 50 | — | — | — | 1.86 / 2.47 s |
| E05 | 900 s (0 s) | 22.8 % | 194 / 335 / 83 | — | — | — | 2.43 / 3.97 s |
| E07 | 900 s (262 s) | 29.8 % | 109 / 215 / 80 | — | — | — | 2.13 / 3.52 s |

Datos completos en `informe.json`. El texto transcrito de cada fragmento se guarda fuera del repositorio, en `/datos/evaluaciones/2026-12-17_113340_whisper-la2-turbo_ninguno`.
