# Evaluación · ASR `whisper-la2-small` · diarizador `ninguno` · 2026-12-17T11:56:47

- **Fragmentos:** E02, E05, E07
- **Fuente:** acelerada (latencia simulada con cómputo), velocidad ×1.0, bloques de 100 ms
- **Equipo:** AMD Ryzen 5 5600X 6-Core Processor · NVIDIA GeForce RTX 2060 · RAM 15.6 GB · Docker: sí
- **Métricas:** WER con normalización v1; DER con collar de 0.25 s sin excluir solapes

## Resultado agregado

| WER global | DER medio | Acierto de rol | Latencia confirmado media / p90 | Latencia parcial | Latencia diarización | RTF cómputo ASR / diar. | VRAM (+MB) | RAM pico (MB) |
|---|---|---|---|---|---|---|---|---|
| 29.8 % | — | — | 4.42 / 9.99 s | 3.03 s | — s | 0.573 / — | 1250 | 1446 |

## Por fragmento

| Fragmento | Duración (excluida) | WER | S / B / I | DER | Confusión | Acierto de rol | Latencia media / p90 |
|---|---|---|---|---|---|---|---|
| E02 | 600 s (0 s) | 25.0 % | 97 / 212 / 61 | — | — | — | 4.42 / 11.03 s |
| E05 | 900 s (0 s) | 30.9 % | 354 / 390 / 86 | — | — | — | 5.91 / 13.55 s |
| E07 | 900 s (262 s) | 32.9 % | 125 / 246 / 75 | — | — | — | 2.92 / 5.39 s |

Datos completos en `informe.json`. El texto transcrito de cada fragmento se guarda fuera del repositorio, en `/datos/evaluaciones/2026-12-17_115647_whisper-la2-small_ninguno`.
