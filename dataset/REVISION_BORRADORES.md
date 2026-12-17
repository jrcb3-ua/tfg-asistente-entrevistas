# Estado de los borradores de referencia (tarjeta 1.7)

> Generados el 2026-12-14 con faster-whisper large-v3 + pyannote community-1 en el equipo de referencia (RTX 2060), en unos 20 minutos para los 10 fragmentos. Revisión automática y de muestras por Claude antes de la corrección manual.

Ficheros en `D:\TFG\datos\referencias\`: corrige `EXX_referencia.txt`; `EXX_borrador.txt` se conserva sin tocar para medir después cuánto se corrigió, y `EXX_dudas.txt` lista las palabras de baja confianza con su minuto (empieza por ellas).

| Fragmento | Líneas | Palabras | Reparto entrevistador / entrevistado | Palabras dudosas | Roles | Qué vigilar al corregir |
|---|---|---|---|---|---|---|
| E01 | 41 | 2 265 | 17 % / 83 % | 39 | ⚠️ estaban al revés: **ya intercambiados** | ✅ **Revisada el 17/12** (49 turnos, 2 266 palabras) |
| E02 | 32 | 1 485 | 37 % / 63 % | 40 | ⚠️ estaban al revés: **ya intercambiados** | ✅ **Revisada el 15/12** (35 turnos, 1 480 palabras) |
| E03 | 41 | 2 420 | 17 % / 83 % | 46 | ✓ | ✅ **Revisada el 17/12** (42 turnos, 2 421 palabras) |
| E04 | 108 | 2 374 | 21 % / 79 % | 145 | ✓ | ✅ **Revisada el 17/12** (109 turnos, 2 436 palabras; 5 s excluidos) |
| E05 | 79 | 2 680 | 16 % / 84 % | 145 | ✓ | ✅ **Revisada el 15/12** (92 turnos, 2 686 palabras) |
| E06 | 86 | 2 647 | 20 % / 79 % | 172 | ✓ (3 líneas como OTRO) | ✅ **Revisada el 17/12** (90 turnos, 2 647 palabras) |
| E07 | 64 | 1 183 | 13 % / 85 % | 78 | ⚠️ estaban al revés: **ya intercambiados** | ✅ **Revisada el 15/12** (69 turnos, 1 351 palabras; 262 s excluidos) |
| E08 | 61 | 1 920 | 55 % / 45 % | 31 | ✓ | ✅ **Revisada el 17/12** (57 turnos, 1 918 palabras) |
| E09 | 87 | 1 387 | 50 % / 50 % | 72 | ⚠️ estaban al revés: **ya intercambiados** | ✅ **Sustituido y revisado el 17/12** (nuevo vídeo; 48 turnos, 2 036 palabras) |
| E10 | 79 | 2 486 | 63 % / 37 % | 91 | ✓ | ✅ **Revisada el 17/12** (83 turnos, 2 486 palabras) |

## Hallazgo: la asignación automática de roles no es fiable

El borrador decidía quién es el entrevistador como «quien hace más preguntas» y falló en 4 de 10 (E01, E02, E07, E09): en los podcasts el invitado hace muchas preguntas retóricas, y en E07 el candidato habla mucho más que la empresa. Se compararon cuatro reglas sobre los 10 fragmentos:

| Regla | Aciertos |
|---|---|
| Habla menos tiempo | **8 / 10** (falla en E08 y E10, donde el entrevistador explica mucho) |
| Mayor densidad de preguntas | 7 / 10 |
| Más preguntas en total (la usada) | 6 / 10 |
| Más preguntas por turno | 2 / 10 |

Se adopta «habla menos» para futuras pre-anotaciones, pero ninguna regla textual es suficiente. Esto respalda que, en directo, el rol se fije con la **huella de voz del entrevistador** registrada antes de empezar (RF-04), y es un dato para la comparativa de diarización de la tarjeta 1.2.

## Orden de corrección recomendado

1. **E02** (periodística, la más corta), **E07** (trabajo) y **E05** (investigación): con estas tres se pueden lanzar las comparativas 1.1 y 1.2.
2. El resto en cualquier orden.

Al terminar cada una: borra la línea `# ESTADO: SIN REVISAR` y ejecuta `docker compose run --rm app asistente referencias validar EXX` (o avísame y lo hago yo).

## Referencias revisadas

| Fragmento | Fecha | Cambio de texto respecto al borrador | Cambio de turnos (DER borrador → referencia) | Notas |
|---|---|---|---|---|
| E02 | 2026-12-15 | 1,1 % de las palabras (2 sustituciones, 5 borradas, 10 añadidas sobre 1 480) | 1,7 % (confusión 1,5 %), además del intercambio de roles | El autor añadió 4 intervenciones cortas («bocadillos») y quitó alguna inventada. Claude puso los tiempos de las líneas nuevas a partir de las marcas por palabra de large-v3 y ajustó 3 fronteras para quitar un solapamiento y una línea de 7,8 s con una sola palabra |

| E07 | 2026-12-15 | 13,5 % (171 palabras añadidas por el autor, casi todas del entrevistador) sobre la parte anotada | 10,7 % (8,4 % de voz que el borrador no detectó) | El entrevistador habla por videollamada unos 6 dB más bajo que el candidato (−28 dB frente a −22 dB; silencio a −54 dB) y ni large-v3 ni pyannote lo detectaron en muchos tramos. El autor transcribió lo que pudo; Claude situó 7 líneas sin tiempo (2 con marcas por palabra, 5 estimadas en la voz del hueco) y marcó como EXCLUIR 28 tramos de voz no anotada (262 s, el 29 % del fragmento) |
| E05 | 2026-12-15 | 0,7 % (6 sustituciones, 10 borradas, 4 añadidas sobre 2 689) | 3,5 % (confusión 2,2 %) | 18 líneas partidas o añadidas sin tiempo, situadas con las marcas por palabra (17 exactas); 2 recolocadas a mano por Claude (03:55 y 12:37). Hay un tercer hablante breve (OTRO, 6 s) |
| E01 | 2026-12-17 | 0,1 % (1 sustitución y 1 palabra añadida por el autor sobre 2 266; «Pascal» → «Abascal») | 1,6 % (confusión 1,5 %), además del intercambio de roles | El autor reorganizó turnos: partió 8 intervenciones mezcladas (preguntas cortas del entrevistador dentro de respuestas). Claude las situó con las marcas por palabra de large-v3 (8/8 exactas) y corrigió a mano 1 frontera (06:38.8 → 06:39.6) que solapaba con la pregunta anterior |
| E03 | 2026-12-17 | 0,3 % (4 sustituciones, 2 palabras añadidas y 1 quitada por el autor sobre 2 421; p. ej. «JEP» → «JEV») | 0,4 % (confusión 0,3 %) | 2 líneas partidas situadas con las marcas por palabra. Claude unificó la grafía «Aislop»/«AI Slop» → «AI slop». Queda una duda léxica sin tocar: «Bombardero cocodrilo» (probablemente el meme «Bombardiro Crocodilo»), a decidir por el autor |
| E04 | 2026-12-17 | 3,2 % (11 sustituciones, 64 palabras añadidas y 2 quitadas por el autor sobre 2 436), casi todo intervenciones del entrevistador que el borrador no recogía | 1,5 % (voz no detectada 0,8 %) | 4 líneas sin tiempo: 2 situadas con las marcas por palabra y 2 estimadas en la voz del hueco (00:38.4 y 04:17.2; posición aproximada). Claude corrigió un rol mal escrito («ENTRAVISTADOR»), tildes y signos en 11 líneas tecleadas y convirtió en EXCLUIR la nota de 5 s ininteligibles (09:10.6). Queda una duda sin tocar en 03:48.4: «y los dos muchos cambios en la Pola» (¿«¿Y has visto muchos cambios…?»?) |
| E06 | 2026-12-17 | 0,1 % (2 sustituciones sobre 2 647: «Poler» → «Pola», «¿Qué» → «¿El») | 3,9 % (confusión 2,9 %) | El autor corrigió sobre todo turnos y hablantes: partió 10 intervenciones cortas mezcladas (11:42-13:28), que Claude situó con las marcas por palabra (10/10 exactas). Hay un tercer hablante (OTRO, 10,6 s) |
| E08 | 2026-12-17 | 0,4 % (3 sustituciones, 1 palabra añadida y 3 quitadas por el autor sobre 1 918; p. ej. «currículum vital» → «currículum vitae», «contratar» → «contratarte») | 1,4 % (confusión 0,8 %) | Pese al volumen muy bajo (−39,6 dB), el borrador era casi correcto. 2 intervenciones partidas (03:20-03:28) situadas con las marcas por palabra. Para el mapa de voz hizo falta un umbral de −42 dB (con −50 dB todo el audio cuenta como voz, porque el ruido de fondo está por encima). Aquí el entrevistador habla más que el candidato (7,5 min frente a 6,4 min): la regla «habla menos = entrevistador» falla en este fragmento |
| E10 | 2026-12-17 | 0,04 % (1 sustitución sobre 2 486: «Copio» → «Copia») | 0,9 % (todo confusión) | 4 intervenciones partidas (06:52 y 13:47) situadas con las marcas por palabra (4/4 exactas). Mapa de voz con umbral de −30 dB: hay música o ruido de fondo por encima de −40 dB. El entrevistador habla más que el candidato (9,4 min frente a 5,2 min): es el segundo caso, tras E08, en que falla la regla «habla menos». Duda léxica sin tocar: «Block», «Block con Qubit» (06:40-06:56) son probablemente los patrones de Flutter «BLoC» y «Cubit» |
| E09 (nuevo) | 2026-12-17 | 0,05 % (1 palabra quitada por el autor sobre 2 036) | < 0,5 % (solo fronteras) | Borrador casi perfecto: buena calidad de audio (−17 dBFS) y roles bien asignados de entrada. El autor movió palabras sueltas entre líneas contiguas («Ah,», «bueno,», «No,»); Claude ajustó 3 de esas fronteras con las marcas por palabra. El mapa de silencios no sirve en este audio (no hay tramos por debajo de −30 dB), pero no hizo falta: no había líneas sin tiempo |

El «cambio respecto al borrador» mide el esfuerzo de corrección y, de forma indirecta, la calidad de large-v3 + pyannote como pre-anotador. No es el WER del sistema, que se mide en 1.1 con otros motores.

## Hallazgo: el interlocutor remoto con volumen bajo (E07)

En E07, la voz del entrevistador (videollamada) está unos 6 dB por debajo de la del candidato y tanto Whisper large-v3 como pyannote la ignoran en buena parte. Es un caso realista para el sistema: un entrevistador presencial con el entrevistado en remoto, o al revés. Consecuencias:
- **Para la evaluación:** los tramos sin anotar se excluyen (EXCLUIR + `E07.uem`) para no penalizar injustamente a ningún motor; E07 se evalúa sobre el 71 % anotado y el informe muestra los segundos excluidos.
- **Para el diseño (tarjetas 1.1, 1.2 y 2.1):** conviene probar una normalización de ganancia (p. ej. `dynaudnorm` de FFmpeg o un control automático de ganancia en la captura) antes del ASR y la diarización, y medir su efecto en E07 y E08 (también de nivel bajo).
- **Mejora posible de la referencia:** volver a pre-anotar solo los tramos excluidos con el audio amplificado y que el autor los corrija; E07 pasaría de 71 % a cerca del 100 % anotado.

## Medida del sesgo del borrador (E05) · resultado aproximado

- El autor transcribió el tramo desde cero sin ver el borrador (`E05_desde_cero.txt`). Claude normalizó el formato y corrigió 18 erratas ortográficas sin tocar el contenido. Por decisión del autor (15/12) es una **medida aproximada**: tiene acento asturiano, palabras locales y habla solapada sin transcribir.
- Comparación en el tramo común **03:03-04:37**, el mismo en las tres versiones, sin tildes para no contar diferencias ortográficas:

| Versiones comparadas | Diferencia | Detalle |
|---|---|---|
| Desde cero ↔ referencia corregida | 38,2 % | 14 sustituidas, 8 borradas, 59 añadidas |
| Desde cero ↔ borrador large-v3 | 38,7 % | 13 sustituidas, 8 borradas, 61 añadidas |
| Referencia corregida ↔ borrador | **0,8 %** | solo 2 palabras cambiadas en el tramo |

- **Lectura:**
  1. La mayor parte de la diferencia son ~50 palabras que la versión desde cero no recoge (habla solapada o rápida). No sirve para decir cuál de las dos es «la correcta».
  2. La referencia corregida es prácticamente igual al borrador: quien corrige con el borrador delante tiende a aceptarlo. En las palabras discutidas hay de los dos tipos:
     - unas en que la versión desde cero estaba claramente equivocada («la puebla» → «la Pola», «Lubones» → «Lugones», «estatus» → «estatuas»);
     - otras en que la referencia conserva lo que dijo el modelo y que es dudoso («en la cola somos tus», «enterose», «si hay una iniciativa»).
  3. Hay, por tanto, **indicio de anclaje al borrador** en los fragmentos difíciles. Al comparar motores (1.1), las referencias pueden favorecer ligeramente a los de la familia Whisper; se indicará como limitación en la memoria. En los fragmentos con audio claro (E02: 1,1 % de corrección) el riesgo es menor.
- **Uso como experimentación:** el tramo ilustra la dificultad del habla dialectal y espontánea: un humano sin borrador y large-v3 discrepan en un 38-39 %.
