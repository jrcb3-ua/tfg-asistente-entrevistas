# Evaluación · ASR `whisper-la2-turbo` · diarizador `ninguno` · 2026-12-17T12:53:14

- **Fragmentos:** E02, E05, E07
- **Fuente:** acelerada (latencia simulada con cómputo), velocidad ×1.0, bloques de 100 ms
- **Equipo:** AMD Ryzen 5 5600X 6-Core Processor · NVIDIA GeForce RTX 2060 · RAM 15.6 GB · Docker: sí
- **Métricas:** WER con normalización v1; DER con collar de 0.25 s sin excluir solapes

## Resultado agregado

| WER global | DER medio | Acierto de rol | Latencia confirmado media / p90 | Latencia parcial | Latencia diarización | RTF cómputo ASR / diar. | VRAM (+MB) | RAM pico (MB) |
|---|---|---|---|---|---|---|---|---|
| 22.4 % | — | — | 2.17 / 3.36 s | 0.90 s | — s | 0.421 / — | 2420 | 2393 |

## Por fragmento

| Fragmento | Duración (excluida) | WER | S / B / I | DER | Confusión | Acierto de rol | Latencia media / p90 |
|---|---|---|---|---|---|---|---|
| E02 | 600 s (0 s) | 14.7 % | 31 / 125 / 61 | — | — | — | 1.86 / 2.44 s |
| E05 | 900 s (0 s) | 22.9 % | 196 / 340 / 81 | — | — | — | 2.45 / 4.18 s |
| E07 | 900 s (262 s) | 29.7 % | 87 / 262 / 54 | — | — | — | 2.20 / 3.48 s |

Datos completos en `informe.json`. El texto transcrito de cada fragmento se guarda fuera del repositorio, en `/datos/evaluaciones/2026-12-17_125314_whisper-la2-turbo_ninguno_agc`.
