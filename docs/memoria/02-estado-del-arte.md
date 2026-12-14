# 2. Estado del arte

> Borrador · Sprint 0 · 2026-12-12 · Referencias en `docs/tfg/BIBLIOGRAFIA.md`

El sistema propuesto combina cinco áreas de investigación: el reconocimiento del habla en tiempo real, la diarización de hablantes, el resumen de diálogos largos, la generación aumentada por recuperación (RAG) con encadenamiento de prompts y el control de las alucinaciones de los modelos de lenguaje. Este capítulo resume el estado de cada una y lo que aporta al diseño.

## 2.1 Reconocimiento del habla en streaming

Whisper [Radford2023] es hoy la referencia abierta en ASR multilingüe. Se entrenó con una enorme cantidad de audio etiquetado de forma débil, lo que le da gran robustez frente a acentos, ruido y dominios distintos, también en castellano. Su arquitectura codificador-decodificador procesa ventanas de 30 segundos y no está pensada para emitir texto mientras se habla.

Para usarlo en directo han surgido políticas que deciden **cuándo** dar por bueno un fragmento de texto:
- **Whisper-Streaming** [Machacek2023] aplica la política *LocalAgreement*: vuelve a transcribir el audio acumulado cada vez que llega un bloque nuevo y confirma solo las palabras en las que coinciden dos pasadas consecutivas. Es el mecanismo «texto parcial que se corrige al confirmarse» que pide el enunciado; sus autores reportan unos 3,3 s de latencia.
- **AlignAtt** [Papi2023] usa la atención cruzada del modelo para estimar qué parte del audio respalda cada palabra y emite texto en cuanto esa parte está disponible.
- **SimulStreaming** [Machacek2025] combina Whisper con AlignAtt y mejora la velocidad de Whisper-Streaming; fue el sistema ganador de IWSLT 2025.
- **Simul-Whisper** [Wang2024] analiza el problema de las palabras cortadas en los límites de bloque y lo mitiga sin reentrenar el modelo.

Frente a estas adaptaciones de Whisper hay motores nativamente de streaming y más ligeros, como Vosk (basado en Kaldi [Povey2011]). Tienen menos latencia y consumo, a costa de precisión.

**Implicación para el TFG.** La elección del motor ASR es un compromiso entre precisión (WER), latencia y recursos que depende del hardware. Por eso se medirá en la comparativa de la tarjeta 1.1 y no se decide de antemano.

## 2.2 Diarización de hablantes

La diarización responde a la pregunta «¿quién habla y cuándo?». Park *et al.* [Park2022] distinguen dos familias:
- **Sistemas modulares:** detección de voz, embeddings de hablante y agrupamiento (*clustering*).
- **Sistemas extremo a extremo** (EEND), que predicen directamente la actividad de cada hablante.

El pipeline de **pyannote** [Bredin2023] combina ambas ideas: un modelo de segmentación local sobre ventanas cortas que gestiona los solapes [Plaquet2023], embeddings por hablante y agrupamiento global. Su versión más reciente, *community-1*, sustituye el agrupamiento jerárquico por VBx [Landini2022] y ofrece una salida «exclusiva», sin solapes, pensada para alinearla con la transcripción [Bredin_community1_2025]. Es un sistema **offline**: necesita el audio completo.

Para trabajar en directo hay dos líneas principales:
- **diart** [Coria2021] aplica la segmentación de pyannote sobre un búfer deslizante que se actualiza cada 500 ms y agrupa de forma incremental, con una latencia configurable entre 0,5 y 5 s.
- **Streaming Sortformer** [Medennikov2025], de NVIDIA, es un modelo extremo a extremo con una caché de hablantes que mantiene la identidad entre bloques, hasta cuatro hablantes.

El caso de la entrevista tiene una particularidad que simplifica el problema: suele haber **dos** interlocutores y uno de ellos, el entrevistador, es conocido de antemano. Esto permite plantear la diarización como **verificación de hablante**: se registra antes de empezar una huella de voz (un embedding tipo d-vector [Wan2018]) y cada segmento se compara con ella. La prueba de concepto de este TFG (tarjeta 0.3) muestra que los embeddings GE2E separan con claridad dos voces en las entrevistas del dataset. Tres algoritmos de agrupamiento distintos coinciden en más del 93 % de las ventanas, con un coste de cómputo de en torno al 1,3 % de la duración del audio en CPU (`docs/tfg/experimentos/2026-12-12_poc_offline.md`).

La métrica estándar es la tasa de error de diarización (DER), que suma falsas alarmas, voz no detectada y confusión de hablante [Bredin2017].

## 2.3 Resumen de diálogos y gestión de la ventana de contexto

El resumen de reuniones y diálogos es más difícil que el de textos escritos: hay disfluencias, información repartida entre turnos y varios hablantes [Rennard2023]. Corpus como AMI [Carletta2005] o QMSum [Zhong2021] se han convertido en referencia; QMSum, además, plantea el resumen **guiado por una consulta**, cercano a nuestro caso, donde el resumen debe servir a los temas del guion.

El problema central de este TFG es la **ventana de contexto**: una entrevista de una hora no debe reenviarse entera al LLM en cada bloque. Hay dos razones:
- el coste y la latencia crecerían sin límite;
- los modelos aprovechan peor la información situada en mitad de contextos largos [Liu2024].

La literatura propone resumir **por etapas** manteniendo fijo el tamaño de entrada: trocear, resumir cada trozo y resumir los resúmenes, como hace Summ^N [Zhang2022], o resumir de forma recursiva textos muy largos [Wu2021]. Otra línea trata el contexto del LLM como una memoria jerárquica, con información activa en el prompt y memoria externa recuperable bajo demanda [Packer2023].

**Implicación para el TFG.** El diseño adopta esta idea:
- cada bloque se resume al cerrarse;
- un resumen global acumulado se actualiza a partir del anterior y del bloque nuevo (entrada acotada, RNF-06);
- los resúmenes de bloque se guardan en la base vectorial para recuperarlos cuando vuelvan a ser relevantes.

## 2.4 Generación aumentada por recuperación y encadenamiento de prompts

La generación aumentada por recuperación (RAG) [Lewis2020] combina un recuperador de fragmentos relevantes con un modelo generador. Así se trabaja con conocimiento externo sin introducirlo entero en el prompt. Las revisiones recientes [Gao2023] recogen sus decisiones de diseño: estrategia de troceado, modelo de embeddings, número de fragmentos recuperados y evaluación. En este TFG, el RAG da acceso al guion, la biografía o el currículum, y a los resúmenes de bloques anteriores.

Para generar sugerencias se usa el **encadenamiento de prompts**: dividir una tarea compleja en pasos, cada uno resuelto con su propio prompt. Wu *et al.* [Wu2022] muestran que encadenar mejora la calidad, la transparencia y el control del usuario frente a un único prompt. Esto es especialmente relevante para la trazabilidad que exige el enunciado: cada paso intermedio (temas abiertos detectados, fragmentos recuperados) queda registrado y justifica la sugerencia final. El razonamiento paso a paso dentro de un único prompt [Wei2022] es una alternativa, pero no deja resultados intermedios verificables por separado.

## 2.5 Alucinaciones y evaluación de resúmenes

Los modelos generativos pueden producir contenido no respaldado por la fuente: son las llamadas alucinaciones [Ji2023]. En resumen abstractivo es un fenómeno frecuente, y las métricas de solapamiento léxico como ROUGE [Lin2004] apenas lo detectan [Maynez2020]. Para medir la **fidelidad** se han propuesto:
- **Inferencia en lenguaje natural:** comprobar si cada frase del resumen se deduce de la fuente [Laban2022].
- **Afirmaciones atómicas:** descomponer el texto en afirmaciones y verificar cada una [Min2023].
- **Un LLM como juez** (*LLM-as-a-judge*), cuya validez y sesgos han sido estudiados [Zheng2023].

Para la similitud semántica con un resumen de referencia se usa además BERTScore [Zhang2020].

**Implicación para el TFG.** El enunciado exige que el resumen «nunca incluya algo que no se haya dicho», y que, si no se puede garantizar, se mida. El diseño combina:
- un control automático (comprobación de entidades y verificación de afirmaciones frente a la transcripción, tarjeta 4.3);
- una métrica de tasa de alucinación (RNF-09);
- una evaluación humana con rúbrica (RNF-18).

## 2.6 Síntesis

| Problema | Estado del arte | Decisión de diseño (provisional) |
|---|---|---|
| ASR en directo | Whisper + políticas de streaming (LocalAgreement, AlignAtt); Vosk como alternativa ligera | Comparar 2-3 motores con datos propios (1.1) |
| Diarización en directo | diart, Streaming Sortformer; pyannote offline como referencia | Comparar con la verificación por huella de voz del entrevistador (1.2) |
| Ventana de contexto | Resumen por etapas, memoria jerárquica | Resumen por bloques + resumen global acumulado + RAG de resúmenes (4.1) |
| Contexto previo | RAG | Base vectorial local con documentos y resúmenes (3.3) |
| Sugerencias trazables | Encadenamiento de prompts | Cadena de 5 pasos con log de cada paso (4.2) |
| Alucinaciones | NLI, afirmaciones atómicas, LLM-as-a-judge | Control + métrica + rúbrica humana (4.3, 6.1, 6.2) |
