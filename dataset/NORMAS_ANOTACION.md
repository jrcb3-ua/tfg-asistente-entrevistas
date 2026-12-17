# Normas de anotación y normalización de las referencias

> Versión 1.1 · 2026-12-15 (añadidos los tramos EXCLUIR) · Tarjeta 1.7 · Requisito RNF-19

Estas normas definen cómo se corrigen a mano las transcripciones de referencia del dataset, contra las que se calculan el WER (transcripción) y el DER (diarización). Seguirlas siempre igual hace que las métricas sean reproducibles y comparables entre motores.

## 1. Flujo de trabajo

```
datos/audio/EXX_*.wav ──► asistente referencias preanotar ──► datos/referencias/
                              (Whisper large-v3 + pyannote)        EXX_borrador.txt      ← no se toca
                                                                    EXX_referencia.txt    ← se corrige aquí
                                                                    EXX_dudas.txt         ← por dónde empezar
                                                                    EXX_preanotacion.json
EXX_referencia.txt corregida ──► asistente referencias validar EXX ──► EXX.rttm (para el DER)
```

1. **Pre-anotación automática** (`scripts\windows\tareas.ps1 -Accion preanotar`): genera el borrador con un modelo **distinto** del que usará el sistema en directo (large-v3 offline frente a turbo/streaming), para no sesgar la referencia hacia el sistema evaluado.
2. **Corrección manual** de `EXX_referencia.txt`, escuchando el audio **entero** (no basta con leer el texto). Herramienta recomendada: un reproductor con atajos para pausar y retroceder 5 s (VLC, o la extensión de VS Code que se prefiera) y el fichero abierto en un editor de texto.
3. **Marcar como revisada:** borrar la primera línea `# ESTADO: SIN REVISAR …`. Mientras exista, ni el validador ni el banco de evaluación aceptan el fichero.
4. **Validar** (`asistente referencias validar EXX`): comprueba el formato, los roles y el orden temporal, y genera `EXX.rttm`.

## 2. Formato

Una línea por turno de habla:

```
[mm:ss.s - mm:ss.s] ROL: texto
[00:12.3 - 00:18.9] ENTREVISTADOR: ¿Y después de aquello qué hizo?
[00:19.2 - 00:31.0] ENTREVISTADO: Bueno, en 2019 cambié de empresa {risas} porque…
```

- **Roles:** `ENTREVISTADOR`, `ENTREVISTADO` y `OTRO` (una tercera persona, p. ej. un segundo entrevistador). En E01-E03 el entrevistador es el presentador del programa.
- **Tiempos:** inicio y fin del turno con precisión de décimas. Las líneas deben estar en orden temporal.
- Las líneas que empiezan por `#` son comentarios y se ignoran.
- **Tramos que no se pueden anotar:** `[mm:ss.s - mm:ss.s] EXCLUIR: motivo`. Úsalo cuando hay voz que no se entiende lo bastante para transcribirla (p. ej. un hablante casi inaudible). Ese tramo sale de la evaluación: ni la referencia ni lo que transcriba el sistema allí cuenta para el WER, y se quita del intervalo evaluado del DER (fichero `EXX.uem`). Si no sabes los tiempos exactos, escribe una línea `EXCLUIR: motivo` sin tiempo entre las líneas que la rodean y avisa: Claude la sitúa con el mapa de voz del audio.
- **Líneas nuevas sin tiempo:** si añades una intervención y no sabes sus tiempos, puedes dejarla sin `[inicio - fin]` y avisar; se sitúa con las marcas por palabra del borrador o, si el modelo no la oyó, con el mapa de voz del audio (queda marcado como estimado en la cabecera).

## 3. Qué corregir en el texto (afecta al WER)

| Caso | Norma | Ejemplo |
|---|---|---|
| Palabras mal reconocidas | Escribir lo que realmente se dice | «único y distante» → «un equidistante» |
| Palabras que faltan o sobran | Añadir u omitir según el audio | — |
| Ortografía | Castellano normativo, con tildes; las tildes cuentan para el WER | «esta» ≠ «está» |
| Puntuación y mayúsculas | Libres: **no cuentan** (se eliminan al normalizar) | — |
| Números | Libres: cifras o letras dan igual, se convierten a palabras al normalizar | «2019» = «dos mil diecinueve» |
| Muletillas no léxicas | Opcionales: eh, em, mm, ah **no cuentan** | — |
| Muletillas léxicas | Escribirlas si se dicen: sí cuentan | «pues», «o sea», «bueno», «¿vale?» |
| Palabras cortadas o repeticiones | Escribir solo la palabra completa que se termina diciendo | «el, el, el proyecto» → «el proyecto» |
| Rasgos dialectales (E04-E06) | Forma normativa si la palabra existe en castellano; la forma oída si es asturiana | «pa» → «para»; «guaje» se mantiene |
| Fragmento ininteligible | `{inaudible}` (no cuenta) | — |
| Eventos no verbales | Entre llaves, no cuentan: `{risas}`, `{ruido}`, `{música}`, `{solape}` | — |
| Nombres propios | Grafía correcta del nombre (buscar si hace falta) | «Kase.O», «Feijóo» |

**Normalización aplicada automáticamente** (versión 1, `src/asistente/evaluacion/normalizacion.py`), igual a la referencia y a la hipótesis: minúsculas, se quitan las anotaciones `{…}`, cifras a palabras («20 %» → «veinte por ciento»), se quitan signos de puntuación y guiones, y se eliminan las muletillas no léxicas. Por eso no hace falta perder tiempo con la puntuación.

## 4. Qué corregir en los turnos (afecta al DER y al acierto de rol)

| Caso | Norma |
|---|---|
| Rol equivocado | Cambiar el rol de la línea. Es lo más importante: el borrador deduce quién es el entrevistador por quién pregunta más, y puede equivocarse |
| Frase atribuida al hablante equivocado | Partir la línea y ajustar los tiempos del corte (basta con ±0,5 s: el DER usa un margen de 0,25 s en cada frontera) |
| Intervención corta («sí», «claro», «mm-hm») del otro hablante dentro de un turno largo | Línea propia solo si es audible y clara; si no, ignorarla |
| Solape real (hablan a la vez más de 1 s) | Dos líneas con tiempos que se solapan, cada una con su rol |
| Silencios largos (> 2 s) dentro de un turno | Partir en dos líneas del mismo rol |
| Tiempos de inicio y fin | No hace falta afinarlos más allá de ±0,5 s, salvo en los cambios de hablante |

## 5. Medida del sesgo del borrador

Para cuantificar cuánto influye partir de un borrador automático:

1. Antes de abrir el borrador de **E05**, transcribe desde cero los minutos **03:00 a 05:00** en un fichero aparte (`E05_desde_cero.txt`, mismo formato).
2. Después, corrige el borrador completo como el resto.
3. Se compara el WER entre las dos versiones de ese tramo. Si la diferencia es pequeña (< 2-3 puntos), partir del borrador no sesga la referencia de forma relevante; el resultado se documenta en la memoria.

## 6. Tiempo estimado

Unos 145 minutos de audio. A un ritmo típico de 3 a 5 veces la duración del audio, la corrección completa lleva entre **8 y 12 horas**. Orden recomendado (para desbloquear antes las comparativas de 1.1 y 1.2): **E02, E07, E05** primero (tres escenarios distintos), y después el resto.
