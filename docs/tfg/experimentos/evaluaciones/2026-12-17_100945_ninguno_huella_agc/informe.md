# Evaluación · ASR `ninguno` · diarizador `huella` · 2026-12-17T10:09:45

- **Fragmentos:** E02, E05, E07
- **Fuente:** acelerada (latencia simulada con cómputo), velocidad ×1.0, bloques de 100 ms
- **Equipo:** AMD Ryzen 5 5600X 6-Core Processor · NVIDIA GeForce RTX 2060 · RAM 15.6 GB · Docker: sí
- **Métricas:** WER con normalización v1; DER con collar de 0.25 s sin excluir solapes

## Resultado agregado

| WER global | DER medio | Acierto de rol | Latencia confirmado media / p90 | Latencia parcial | Latencia diarización | RTF cómputo ASR / diar. | VRAM (+MB) | RAM pico (MB) |
|---|---|---|---|---|---|---|---|---|
| — | 16.6 % | 86.4 % | — / — s | — s | 0.53 s | — / 0.020 | 505 | 1744 |

## Por fragmento

| Fragmento | Duración (excluida) | WER | S / B / I | DER | Confusión | Acierto de rol | Latencia media / p90 |
|---|---|---|---|---|---|---|---|
| E02 | 600 s (0 s) | — | — / — / — | 10.7 % | 2.2 % | 92.4 % | — / — s |
| E05 | 900 s (0 s) | — | — / — / — | 13.8 % | 4.8 % | 89.3 % | — / — s |
| E07 | 900 s (262 s) | — | — / — / — | 25.3 % | 5.4 % | 77.4 % | — / — s |

Datos completos en `informe.json`. El texto transcrito de cada fragmento se guarda fuera del repositorio, en `/datos/evaluaciones/2026-12-17_100945_ninguno_huella_agc`.
