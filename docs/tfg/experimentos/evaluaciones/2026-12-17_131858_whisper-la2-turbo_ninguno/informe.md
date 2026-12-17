# Evaluación · ASR `whisper-la2-turbo` · diarizador `ninguno` · 2026-12-17T13:18:58

- **Fragmentos:** E02, E05, E07
- **Fuente:** acelerada (latencia simulada con cómputo), velocidad ×1.0, bloques de 100 ms
- **Equipo:** AMD Ryzen 5 5600X 6-Core Processor · NVIDIA GeForce RTX 2060 · RAM 15.6 GB · Docker: sí
- **Métricas:** WER con normalización v1; DER con collar de 0.25 s sin excluir solapes

## Resultado agregado

| WER global | DER medio | Acierto de rol | Latencia confirmado media / p90 | Latencia parcial | Latencia diarización | RTF cómputo ASR / diar. | VRAM (+MB) | RAM pico (MB) |
|---|---|---|---|---|---|---|---|---|
| 15.5 % | — | — | 1.89 / 2.44 s | 0.70 s | — s | 0.418 / — | 2360 | 2392 |

## Por fragmento

| Fragmento | Duración (excluida) | WER | S / B / I | DER | Confusión | Acierto de rol | Latencia media / p90 |
|---|---|---|---|---|---|---|---|
| E02 | 600 s (0 s) | 8.9 % | 30 / 40 / 62 | — | — | — | 1.76 / 2.29 s |
| E05 | 900 s (0 s) | 15.2 % | 215 / 98 / 97 | — | — | — | 2.04 / 2.67 s |
| E07 | 900 s (262 s) | 23.3 % | 89 / 129 / 98 | — | — | — | 1.86 / 2.34 s |

Datos completos en `informe.json`. El texto transcrito de cada fragmento se guarda fuera del repositorio, en `/datos/evaluaciones/2026-12-17_131858_whisper-la2-turbo_ninguno`.
