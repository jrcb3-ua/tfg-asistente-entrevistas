# Experimento · ASR en streaming y diarización en línea · 2026-12-17

- **Objetivo:** comparar candidatos de ASR en streaming (tarjeta 1.1 → ADR-006) y de diarización en línea (tarjeta 1.2 → ADR-007) con el mismo procedimiento y los mismos fragmentos. Requisitos: RNF-04 (latencia media ≤ 3 s), RNF-07 (WER), RNF-08 (DER), RNF-15 (decisión justificada).
- **Hardware:** equipo de referencia `pc-jose`: Ryzen 5 5600X, RTX 2060 12 GB, 16 GB de RAM, Windows 11. Los modelos se ejecutan en Docker Desktop + WSL2 con GPU (ADR-001).
- **Software:** imagen `tfg-asistente:0.1` reconstruida el 17/12:
  - Python 3.12, PyTorch 2.11.0+cu128;
  - faster-whisper 1.2.1 (CTranslate2 4.9.3, float16 en GPU), vosk 0.3.45 (CPU);
  - pyannote.audio 4.2.0 (WeSpeaker ResNet34 para *embeddings*; community-1 como cota superior);
  - Silero VAD (el incluido en faster-whisper).
- **Datos:** E02 (periodística, estudio, 9:59), E05 (investigación, grabación de campo con ruido y acento asturiano, 15:00) y E07 (trabajo por videollamada, entrevistador ≈ 6 dB más bajo, 15:00; 262 s excluidos). Son las tres referencias revisadas a mano cuando se lanzó la comparativa; cubren los tres escenarios.
- **Procedimiento:** banco de la tarjeta 1.3 (`asistente evaluar`). El audio se entrega en bloques de 0,1 s, como haría el micrófono.
  - **Modo acelerado con latencia simulada:** el audio se entrega sin esperas y la latencia de cada salida se reconstruye con el tiempo de cómputo medido de cada llamada:
    - instante de salida = max(instante en que sonó el bloque, fin de la llamada anterior) + cómputo;
    - `evaluacion/cronometro.py`; es el mismo enfoque «consciente del cómputo» de Macháček et al. (2023).
    - En las comparativas aceleradas (secciones 2, 3 y 4.1) la latencia del ASR se midió **por evento**: instante en que sale confirmado un grupo de palabras menos el instante en que terminó de sonar la última. Esto infravalora algo la latencia de las primeras palabras del grupo. Es igual para todos los candidatos, así que la comparación entre ellos es válida.
    - En **tiempo real** (sección 4.2) la latencia es **por palabra**, más estricta. Es la cifra definitiva para RNF-04. Tras el experimento, el modo acelerado también mide por palabra (`cronometro.py`, 17/12).
  - Cada candidato se mide por separado: ASR sin diarización y diarización sin ASR.
  - La prueba definitiva en tiempo real, con ASR y diarización juntos en la GPU, está en la sección 4.
  - **Métricas:**
    - WER con la normalización v1;
    - DER con collar de 0,25 s, solapes incluidos y zonas EXCLUIR fuera;
    - acierto de rol: fracción de la voz de referencia cuyo rol (entrevistador/entrevistado) coincide;
    - RTF de cómputo;
    - incremento de VRAM (nvidia-smi, pico menos línea base) y pico de RAM del proceso.
- **Comando para reproducir:** `scripts\windows\tareas.ps1 -Accion comparativas` (acción `comparativas` de `scripts/windows/tareas.ps1`), o en el contenedor:
  `asistente evaluar E02 E05 E07 --asr <candidato> --diarizador <candidato> --acelerado [--agc]`.
- **Informes completos** (JSON + Markdown por candidato): `docs/tfg/experimentos/evaluaciones/2026-12-17_*`. Hipótesis por fragmento: `D:\TFG\datos\evaluaciones\` (no se versionan).

## 1. Candidatos

### ASR en streaming (1.1)

| Nombre en el banco | Qué es | Familia |
|---|---|---|
| `whisper-vad-turbo` | **Línea base** «lo más simple»: Silero VAD detecta el fin de cada enunciado (≥ 0,6 s de silencio o 15 s como máximo) y Whisper large-v3-turbo lo transcribe entero. Sin texto parcial | Whisper |
| `whisper-la2-turbo` / `-small` / `-large-v3` | Whisper en streaming con la política **LocalAgreement-2** (Macháček et al., 2023): cada 1 s se retranscribe el búfer (máx. 15 s) y se confirman las palabras en que coinciden dos hipótesis seguidas. Implementación propia (`asr/local_agreement.py`) | Whisper |
| `vosk-small-es-0.42` / `vosk-es-0.42` | Reconocedor Kaldi de streaming nativo, en CPU, con los modelos oficiales en castellano (39 MB / 1,4 GB) | Kaldi (no Whisper) |

No medidos, con motivo:
- **SimulStreaming** (política AlignAtt): necesita la implementación de Whisper en PyTorch y no la de CTranslate2. El propio grupo de Macháček lo presenta como sucesor de LocalAgreement, con calidad parecida y menor latencia; se deja como mejora futura.
- **Parakeet/Canary (NVIDIA NeMo):** exigen una imagen aparte con NeMo, y el modelo multilingüe en streaming no tiene una versión estable para castellano.

### Diarización en línea (1.2)

| Nombre | Qué es |
|---|---|
| `huella` | **Verificación del entrevistador.** Cada 0,5 s se extrae el *embedding* (WeSpeaker ResNet34) de la ventana de 1,5 s y se compara con la huella del entrevistador, registrada con sus primeros 15 s de voz. Hay dos clases fijas y un umbral adaptativo (se forma un modelo del «otro» con lo que no se parece a la huella). Voto mayoritario con 1 paso de adelanto |
| `agrupamiento` | **Agrupamiento incremental sin registro previo:** misma idea que diart (Coria et al., 2021), reimplementada con los modelos actuales. Como mucho 3 hablantes. El rol se asigna con la regla causal «el que menos ha hablado hasta ahora es el entrevistador» |
| `pyannote-offline` | **Cota superior:** pyannote community-1 sobre la grabación completa al terminar (no es streaming) |

Descartados sin medir:
- **diart 0.9.2:** exige `numpy<2` y recomienda `pyannote.audio<3.1`, incompatibles con el stack (numpy 2.5, pyannote 4.2). Su última versión es de 2024. Su enfoque queda representado por `agrupamiento`.
- **NVIDIA Streaming Sortformer:** requiere NeMo en una imagen aparte de ≈ 10 GB, y su entrenamiento es mayoritariamente en inglés. Queda como trabajo futuro si `huella` no bastara.

Limitación de `huella`: en el banco, la huella se toma de los primeros 15 s del entrevistador en la propia grabación. En el sistema real se grabaría antes de empezar, con el mismo micrófono. Por tanto, el resultado es algo optimista.

## 2. Resultados de ASR (E02 + E05 + E07, 40 min de audio)

| Candidato | WER global | WER E02 / E05 / E07 | Latencia confirmada media / p90 (s) | Latencia del parcial (s) | RTF de cómputo | VRAM (+MB) | RAM pico (MB) |
|---|---|---|---|---|---|---|---|
| whisper-vad-turbo | **15,0 %** | 9,0 / 15,0 / 21,7 | 5,11 / 11,00 | — (no hay parcial) | 0,073 | 1 988 | 2 392 |
| whisper-la2-turbo (1.ª versión) | 22,5 % | 15,3 / 22,8 / 29,8 | **2,14 / 3,32** | 0,89 | 0,426 | 2 390 | 2 393 |
| whisper-la2-turbo + AGC (1.ª versión) | 22,4 % | 14,7 / 22,9 / 29,7 | 2,17 / 3,36 | 0,90 | 0,421 | 2 420 | 2 393 |
| whisper-la2-small | 29,8 % | 25,0 / 30,9 / 32,9 | 4,42 / 9,99 | 3,03 | 0,573 | 1 250 | 1 446 |
| whisper-la2-large-v3 | 26,2 % | 23,7 / 24,8 / 31,9 | 30,0 / 53,9 (cola creciente) | 29,1 | 0,943 | 4 674 | 3 795 |
| vosk-es-0.42 (CPU) | 29,6 % | 21,1 / 32,7 / 32,8 | 2,48 / 3,41 | 0,09 | 0,235 | 73 | 4 431 |
| vosk-small-es-0.42 (CPU) | 40,4 % | 30,4 / 44,1 / 44,0 | 1,13 / 1,42 | 0,02 | 0,061 | 2 | 929 |

Observaciones:
- **Calidad frente a latencia.** La línea base por enunciados es la más precisa, porque Whisper ve frases completas. Pero confirma tarde: hasta el final de cada enunciado, y en monólogos largos hasta 15 s. Su latencia media (5,1 s) incumple RNF-04 (≤ 3 s).
- **La primera versión de LocalAgreement-2 cumplía la latencia, pero perdía palabras.**
  - Tenía 145 borrados en E02 frente a 33 de la línea base, en tramos de 4-7 palabras repartidos por todo el audio.
  - Causa: se le pasaba a Whisper como contexto (`initial_prompt`) texto ya confirmado que seguía dentro del búfer de audio. Whisper tiende entonces a no volver a transcribir ese tramo y se salta lo que viene a continuación.
  - El repositorio de referencia solo usa como contexto lo que ya salió del búfer.
  - Corregido el 17/12, con un test que lo comprueba (`test_local_agreement_no_da_como_contexto_lo_que_sigue_en_el_bufer`). El resultado corregido está en la sección 4.
- **large-v3 no da abasto.** Retranscribir el búfer cada segundo cuesta casi lo mismo que el audio (RTF 0,94 de media, ≈ 1,0 en E05 y E07). La cola crece y la latencia llega a 2 minutos. **small** es peor en calidad y, por sorpresa, más lento que turbo. Una explicación probable, no comprobada: turbo tiene solo 4 capas de decodificador frente a las 12 de small, y en GPU la decodificación pesa más que el codificador.
- **Vosk:** el modelo grande cumple la latencia, pero su WER es el doble que el de Whisper en E05 (acento, ruido) y ocupa 4,4 GB de RAM. El pequeño es muy rápido, pero su WER (40 %) lo descarta.
- **AGC (control automático de ganancia)** no cambia el WER de Whisper (22,5 → 22,4 %): Whisper ya es robusto al nivel de entrada.
- **Variabilidad entre ejecuciones:** LA2-turbo + AGC se ejecutó dos veces (10:08 y 12:53) y dio 22,8 % y 22,4 %. Diferencias de ±0,4 puntos no son significativas; en la tabla figura la segunda.
- **E07 es el fragmento más difícil para todos.** Es la voz baja del entrevistador por videollamada y tiene el 29 % de voz excluida en la referencia.

## 3. Resultados de diarización (E02 + E05 + E07)

| Candidato | DER medio | DER E02 / E05 / E07 | de ello, confusión media | Acierto de rol | Latencia (s) | RTF de cómputo | VRAM (+MB) |
|---|---|---|---|---|---|---|---|
| huella | 17,8 % | 11,2 / 14,0 / 28,3 | 4,9 % | 85,1 % | 0,52 | 0,018 | 506 |
| **huella + AGC** | **16,6 %** | 10,7 / 13,8 / 25,3 | 4,1 % | **86,4 %** | 0,52 | 0,020 | 505 |
| agrupamiento | 17,5 % | 13,4 / 15,2 / 23,8 | 4,6 % | 80,0 % | 0,52 | 0,018 | 505 |
| pyannote-offline (cota) | 17,8 % | 9,5 / 17,1 / 26,9 | 2,3 % | 84,0 % | al terminar la entrevista | 0,036 | 2 835 |

Observaciones:
- **Los tres métodos tienen un DER parecido, y el error dominante no es confundir hablantes, sino la voz no detectada.** En E07 es del 17 % (pyannote: 24 %). La confusión de los candidatos en línea (2-8 %) duplica la de pyannote, pero su detector de voz recupera más voz baja.
- **El acierto de rol es lo que más importa para la aplicación** (sugerencias para el entrevistador, resumen por rol). Ahí gana `huella`.
  - `agrupamiento` depende de la regla «habla menos», que falla al principio (aún no sabe quién es quién) y en entrevistas donde el entrevistador habla más.
  - E08, revisada después, es un caso así: el entrevistador habla 7,5 min frente a 6,4 min.
- **El AGC ayuda a la diarización en el fragmento con la voz baja** (E07: DER 28,3 → 25,3 %, rol 74,3 → 77,4 %). En el resto es neutro.
- **Coste:** latencia ≈ 0,5 s (un paso de 0,5 s de adelanto + cómputo) y RTF ≈ 0,02. Deja la GPU casi libre para el ASR y el LLM.

## 4. Cierre: LocalAgreement-2 corregido y prueba en tiempo real

Comando: `scripts\windows\tareas.ps1 -Accion s1final` (acción `s1final`), 17/12 de 14:19 a 14:59.

### 4.1 Whisper turbo + LocalAgreement-2 corregido (acelerado)

| Candidato | WER global | WER E02 / E05 / E07 | Borrados E02 / E05 / E07 | Latencia confirmada media / p90 (s) | Latencia del parcial (s) | RTF de cómputo | VRAM (+MB) |
|---|---|---|---|---|---|---|---|
| whisper-vad-turbo (línea base, de la sección 2) | 15,0 % | 9,0 / 15,0 / 21,7 | 33 / 104 / 95 | 5,11 / 11,00 | — | 0,073 | 1 988 |
| whisper-la2-turbo (1.ª versión) | 22,5 % | 15,3 / 22,8 / 29,8 | 145 / 335 / 215 | 2,14 / 3,32 | 0,89 | 0,426 | 2 390 |
| **whisper-la2-turbo corregido** | **15,5 %** | 8,9 / 15,2 / 23,3 | 40 / 98 / 129 | **1,89 / 2,44** | **0,70** | 0,418 | 2 360 |

Con el contexto corregido, los borrados vuelven al nivel de la línea base. El WER queda a 0,5 puntos de ella, dentro de la variabilidad entre ejecuciones, con algo más de un tercio de su latencia (1,89 s frente a 5,11 s) y con texto parcial a 0,7 s.

### 4.2 Combinación completa en tiempo real

`whisper-la2-turbo` + `huella` + AGC, con el audio entregado a su ritmo real (factor 1,001). ASR y diarización funcionan a la vez en la misma GPU, como en la aplicación. La latencia es por palabra y se mide con el reloj de pared.

| Fragmento | WER | DER | Acierto de rol | Latencia confirmada media / mediana / p90 / máx. (s) | Latencia del parcial media / p90 (s) |
|---|---|---|---|---|---|
| E02 | 10,6 % | 10,7 % | 92,4 % | 2,25 / 2,17 / 2,87 / 6,19 | 1,19 / 1,90 |
| E05 | 15,8 % | 13,8 % | 89,3 % | 2,81 / 2,42 / 4,60 / 12,79 | 1,79 / 3,65 |
| E07 | 23,8 % | 25,3 % | 77,4 % | 2,62 / 2,18 / 3,76 / 15,64 | 1,77 / 3,73 |
| **Global / media** | **16,3 %** | **16,6 %** | **86,4 %** | **2,56 / — / 3,74 / —** | **1,58 / —** |

Recursos con todo en marcha: VRAM +2,8 GB (de 12 GB) y RAM del proceso 2,4 GB.

Observaciones:
- **Se cumple RNF-04** (latencia media ≤ 3 s) en los tres fragmentos. El peor es E05, con 2,81 s. El p90 está entre 2,9 y 4,6 s, y hay picos de hasta 16 s en tramos largos sin acuerdo entre hipótesis.
- **La latencia en tiempo real (2,56 s) es mayor que la simulada (1,89 s) por dos razones:**
  - la medida es por palabra en lugar de por evento;
  - el ASR comparte la GPU con la diarización.
- **El WER sube 0,8 puntos respecto a la ejecución acelerada** (15,5 → 16,3 %). Al entregar el audio en tiempo real, cada iteración ve un búfer algo distinto, según cuánto tardó la anterior.
- **El DER y el rol coinciden con los de la diarización por separado.** Compartir la GPU con el ASR no la perjudica.

## 5. Límites de validez

- **Solo 3 fragmentos (40 min).** Se repetirá con los 10 al cerrar el dataset (tarjeta 6.1).
- **La latencia simulada supone cada motor solo en la máquina.** La medida conjunta en tiempo real está en la sección 4.
- **Referencias sesgadas hacia la pre-anotación** con faster-whisper large-v3 (ver la medida del sesgo de anclaje en `dataset/REVISION_BORRADORES.md`). Puede favorecer a los candidatos de la familia Whisper. Vosk sirve de contraste.
- **La huella sale de la propia grabación** (ver sección 1).
