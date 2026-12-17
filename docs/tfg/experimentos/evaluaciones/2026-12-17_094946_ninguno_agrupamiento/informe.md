# Evaluación · ASR `ninguno` · diarizador `agrupamiento` · 2026-12-17T09:49:46

- **Fragmentos:** E02, E05, E07
- **Fuente:** acelerada (latencia simulada con cómputo), velocidad ×1.0, bloques de 100 ms
- **Equipo:** AMD Ryzen 5 5600X 6-Core Processor · NVIDIA GeForce RTX 2060 · RAM 15.6 GB · Docker: sí
- **Métricas:** WER con normalización v1; DER con collar de 0.25 s sin excluir solapes

## Resultado agregado

| WER global | DER medio | Acierto de rol | Latencia confirmado media / p90 | Latencia parcial | Latencia diarización | RTF cómputo ASR / diar. | VRAM (+MB) | RAM pico (MB) |
|---|---|---|---|---|---|---|---|---|
| — | 17.5 % | 80.0 % | — / — s | — s | 0.53 s | — / 0.018 | 505 | 1688 |

## Por fragmento

| Fragmento | Duración (excluida) | WER | S / B / I | DER | Confusión | Acierto de rol | Latencia media / p90 |
|---|---|---|---|---|---|---|---|
| E02 | 600 s (0 s) | — | — / — / — | 13.4 % | 4.5 % | 84.6 % | — / — s |
| E05 | 900 s (0 s) | — | — / — / — | 15.2 % | 6.0 % | 87.1 % | — / — s |
| E07 | 900 s (262 s) | — | — / — / — | 23.8 % | 3.3 % | 68.3 % | — / — s |

Datos completos en `informe.json`. El texto transcrito de cada fragmento se guarda fuera del repositorio, en `/datos/evaluaciones/2026-12-17_094946_ninguno_agrupamiento`.
