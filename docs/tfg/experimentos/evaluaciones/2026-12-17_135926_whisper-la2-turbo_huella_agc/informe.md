# Evaluación · ASR `whisper-la2-turbo` · diarizador `huella` · 2026-12-17T13:59:26

- **Fragmentos:** E02, E05, E07
- **Fuente:** tiempo real, velocidad ×1.0, bloques de 100 ms
- **Equipo:** AMD Ryzen 5 5600X 6-Core Processor · NVIDIA GeForce RTX 2060 · RAM 15.6 GB · Docker: sí
- **Métricas:** WER con normalización v1; DER con collar de 0.25 s sin excluir solapes

## Resultado agregado

| WER global | DER medio | Acierto de rol | Latencia confirmado media / p90 | Latencia parcial | Latencia diarización | RTF cómputo ASR / diar. | VRAM (+MB) | RAM pico (MB) |
|---|---|---|---|---|---|---|---|---|
| 16.3 % | 16.6 % | 86.4 % | 2.56 / 3.74 s | 1.58 s | — s | — / — | 2830 | 2391 |

## Por fragmento

| Fragmento | Duración (excluida) | WER | S / B / I | DER | Confusión | Acierto de rol | Latencia media / p90 |
|---|---|---|---|---|---|---|---|
| E02 | 600 s (0 s) | 10.6 % | 52 / 38 / 67 | 10.7 % | 2.2 % | 92.4 % | 2.25 / 2.87 s |
| E05 | 900 s (0 s) | 15.8 % | 217 / 98 / 109 | 13.8 % | 4.8 % | 89.3 % | 2.81 / 4.60 s |
| E07 | 900 s (262 s) | 23.8 % | 79 / 141 / 102 | 25.3 % | 5.4 % | 77.4 % | 2.62 / 3.76 s |

Datos completos en `informe.json`. El texto transcrito de cada fragmento se guarda fuera del repositorio, en `/datos/evaluaciones/2026-12-17_135926_whisper-la2-turbo_huella_agc`.
