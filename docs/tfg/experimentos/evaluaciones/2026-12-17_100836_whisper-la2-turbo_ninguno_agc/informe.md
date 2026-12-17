# Evaluación · ASR `whisper-la2-turbo` · diarizador `ninguno` · 2026-12-17T10:08:36

- **Fragmentos:** E02, E05, E07
- **Fuente:** acelerada (latencia simulada con cómputo), velocidad ×1.0, bloques de 100 ms
- **Equipo:** AMD Ryzen 5 5600X 6-Core Processor · NVIDIA GeForce RTX 2060 · RAM 15.6 GB · Docker: sí
- **Métricas:** WER con normalización v1; DER con collar de 0.25 s sin excluir solapes

## Resultado agregado

| WER global | DER medio | Acierto de rol | Latencia confirmado media / p90 | Latencia parcial | Latencia diarización | RTF cómputo ASR / diar. | VRAM (+MB) | RAM pico (MB) |
|---|---|---|---|---|---|---|---|---|
| 22.8 % | — | — | 2.23 / 3.57 s | 0.89 s | — s | 0.416 / — | 2203 | 2390 |

## Por fragmento

| Fragmento | Duración (excluida) | WER | S / B / I | DER | Confusión | Acierto de rol | Latencia media / p90 |
|---|---|---|---|---|---|---|---|
| E02 | 600 s (0 s) | 15.5 % | 31 / 132 / 66 | — | — | — | 1.86 / 2.43 s |
| E05 | 900 s (0 s) | 22.4 % | 198 / 337 / 68 | — | — | — | 2.58 / 4.55 s |
| E07 | 900 s (262 s) | 31.7 % | 106 / 247 / 77 | — | — | — | 2.24 / 3.75 s |

Datos completos en `informe.json`. El texto transcrito de cada fragmento se guarda fuera del repositorio, en `/datos/evaluaciones/2026-12-17_100836_whisper-la2-turbo_ninguno_agc`.
