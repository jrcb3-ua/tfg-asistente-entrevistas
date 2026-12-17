# Evaluación · ASR `whisper-vad-turbo` · diarizador `ninguno` · 2026-12-17T11:16:07

- **Fragmentos:** E02, E05, E07
- **Fuente:** acelerada (latencia simulada con cómputo), velocidad ×1.0, bloques de 100 ms
- **Equipo:** AMD Ryzen 5 5600X 6-Core Processor · NVIDIA GeForce RTX 2060 · RAM 15.6 GB · Docker: sí
- **Métricas:** WER con normalización v1; DER con collar de 0.25 s sin excluir solapes

## Resultado agregado

| WER global | DER medio | Acierto de rol | Latencia confirmado media / p90 | Latencia parcial | Latencia diarización | RTF cómputo ASR / diar. | VRAM (+MB) | RAM pico (MB) |
|---|---|---|---|---|---|---|---|---|
| 15.0 % | — | — | 5.11 / 11.00 s | — s | — s | 0.073 / — | 1988 | 2392 |

## Por fragmento

| Fragmento | Duración (excluida) | WER | S / B / I | DER | Confusión | Acierto de rol | Latencia media / p90 |
|---|---|---|---|---|---|---|---|
| E02 | 600 s (0 s) | 9.0 % | 21 / 33 / 79 | — | — | — | 5.53 / 12.03 s |
| E05 | 900 s (0 s) | 15.0 % | 199 / 104 / 100 | — | — | — | 6.84 / 13.23 s |
| E07 | 900 s (262 s) | 21.7 % | 94 / 95 / 105 | — | — | — | 2.95 / 7.74 s |

Datos completos en `informe.json`. El texto transcrito de cada fragmento se guarda fuera del repositorio, en `/datos/evaluaciones/2026-12-17_111607_whisper-vad-turbo_ninguno`.
