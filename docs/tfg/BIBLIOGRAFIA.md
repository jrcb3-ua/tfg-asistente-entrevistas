# Bibliografía del TFG

> Última actualización: 2026-12-12 · Tarjeta 0.1

Cada entrada indica: **clave** (para citar en la memoria), referencia completa, enlace o DOI, y **qué aporta al TFG**. Todas las referencias se han comprobado en su fuente (arXiv, ACL Anthology, ACM, IEEE o documentación oficial). Las claves siguen el formato `ApellidoAño`.

**Resumen por tema**

| # | Tema | Referencias |
|---|---|---|
| T1 | ASR en streaming | 6 |
| T2 | Diarización (offline y en línea) | 8 |
| T3 | Resumen de diálogos y reuniones; ventana de contexto | 6 |
| T4 | RAG y *prompt chaining* | 4 |
| T5 | Alucinaciones y evaluación de resúmenes | 7 |
| — | Métricas y herramientas de evaluación de audio | 2 |

---

## T1 · Reconocimiento del habla (ASR) en streaming

**Radford2023** — Radford, A., Kim, J. W., Xu, T., Brockman, G., McLeavey, C., Sutskever, I. (2023). *Robust Speech Recognition via Large-Scale Weak Supervision*. Proceedings of ICML 2023. arXiv:2212.04356.
→ Artículo de **Whisper**, el modelo base de la mayoría de opciones locales (faster-whisper, Whisper-Streaming, SimulStreaming). Justifica su robustez multilingüe (incluido el castellano) y explica por qué no es nativamente de streaming: procesa ventanas de 30 s.

**Machacek2023** — Macháček, D., Dabre, R., Bojar, O. (2023). *Turning Whisper into Real-Time Transcription System*. Proceedings of IJCNLP-AACL 2023 (System Demonstrations). arXiv:2307.14743.
→ **Whisper-Streaming**: convierte Whisper en un sistema en tiempo real con la política *LocalAgreement* (se confirma el texto en el que coinciden dos pasadas consecutivas). Es exactamente el mecanismo «texto parcial → confirmado» que pide el cliente; los autores reportan unos 3,3 s de latencia.

**Machacek2025** — Macháček, D., Polák, P. (2025). *Simultaneous Translation with Offline Speech and LLM Models in CUNI Submission to IWSLT 2025*. Proceedings of IWSLT 2025, pp. 389-398. DOI: 10.18653/v1/2025.iwslt-1.41.
→ Presenta **SimulStreaming** (Whisper + política AlignAtt), sucesor de Whisper-Streaming y sistema ganador de IWSLT 2025. Candidato principal para la comparativa 1.1; también propone una medida mejorada de latencia de ASR, útil para nuestra métrica de latencia.

**Papi2023** — Papi, S., Turchi, M., Negri, M. (2023). *AlignAtt: Using Attention-based Audio-Translation Alignments as a Guide for Simultaneous Speech Translation*. Proceedings of Interspeech 2023. arXiv:2305.11408.
→ Política **AlignAtt**: usa la atención cruzada del modelo para decidir cuándo emitir texto sin esperar al final de la frase. Explica la base teórica de SimulStreaming.

**Wang2024** — Wang, H., Hu, G., Lin, G., Zhang, W.-Q., Li, J. (2024). *Simul-Whisper: Attention-Guided Streaming Whisper with Truncation Detection*. Proceedings of Interspeech 2024. arXiv:2406.10052.
→ Otra forma de hacer Whisper en streaming sin reentrenar; analiza el problema de las palabras cortadas entre bloques de audio y lo cuantifica (≈1,46 puntos de WER con bloques de 1 s). Útil para elegir el tamaño de bloque.

**Povey2011** — Povey, D. et al. (2011). *The Kaldi Speech Recognition Toolkit*. IEEE ASRU Workshop 2011.
→ Base de **Vosk**, la alternativa ligera y nativamente en streaming que se compara frente a Whisper en 1.1 (menos precisión, muy poca latencia y consumo).

## T2 · Diarización de hablantes

**Park2022** — Park, T. J., Kanda, N., Dimitriadis, D., Han, K. J., Watanabe, S., Narayanan, S. (2022). *A Review of Speaker Diarization: Recent Advances with Deep Learning*. Computer Speech & Language, 72, 101317. arXiv:2101.09624.
→ Revisión general del campo. Sirve como marco del capítulo de estado del arte: enfoques modulares (VAD + embeddings + clustering) frente a extremo a extremo (EEND), métricas y retos (solapes, número de hablantes).

**Bredin2023** — Bredin, H. (2023). *pyannote.audio 2.1 speaker diarization pipeline: principle, benchmark, and recipe*. Proceedings of Interspeech 2023.
→ Describe el pipeline de **pyannote** (segmentación local + embeddings + clustering), el estándar abierto de diarización offline. Es la referencia «de calidad superior» con la que comparar las opciones en línea.

**Plaquet2023** — Plaquet, A., Bredin, H. (2023). *Powerset multi-class cross entropy loss for neural speaker diarization*. Proceedings of Interspeech 2023. arXiv:2310.13025.
→ Modelo de segmentación que usan las versiones actuales de pyannote; explica cómo se gestionan los solapes de voz.

**Bredin_community1_2025** — pyannoteAI (2025). *Community-1: Unleashing open-source diarization* (pyannote.audio 4.0). Documentación técnica: https://www.pyannote.ai/blog/community-1
→ Documentación oficial del modelo de diarización offline más reciente de pyannote (reduce la confusión de hablantes y añade una salida «exclusiva» sin solapes, pensada para alinear con Whisper). Referencia técnica para la prueba de concepto y la comparativa 1.2.

**Landini2022** — Landini, F., Profant, J., Diez, M., Burget, L. (2022). *Bayesian HMM clustering of x-vector sequences (VBx) in speaker diarization*. Computer Speech & Language, 71, 101254.
→ Algoritmo de clustering **VBx**, el que adopta pyannote *community-1* (pyannote.audio 4.0) en sustitución del clustering jerárquico, con mejor recuento de hablantes.

**Coria2021** — Coria, J. M., Bredin, H., Ghannay, S., Rosset, S. (2021). *Overlap-aware low-latency online speaker diarization based on end-to-end local segmentation*. IEEE ASRU 2021, pp. 1139-1146. DOI: 10.1109/ASRU51503.2021.9688044.
→ Base de **diart**: diarización **en línea** con un búfer deslizante actualizado cada 500 ms y latencia configurable entre 0,5 y 5 s. Candidata directa para 1.2.

**Medennikov2025** — Medennikov, I. et al. (2025). *Streaming Sortformer: Speaker Cache-Based Online Speaker Diarization with Arrival-Time Ordering*. Proceedings of Interspeech 2025. arXiv:2507.18446.
→ **Streaming Sortformer** (NVIDIA NeMo): diarización extremo a extremo en streaming con caché de hablantes, hasta 4 hablantes. Candidata de alta calidad para 1.2 si el equipo tiene GPU NVIDIA.

**Wan2018** — Wan, L., Wang, Q., Papir, A., López Moreno, I. (2018). *Generalized End-to-End Loss for Speaker Verification*. IEEE ICASSP 2018. arXiv:1710.10467.
→ Modelo **GE2E** de embeddings de voz (*d-vectors*) que usa Resemblyzer en la prueba de concepto 0.3. Fundamenta la opción «verificación con la huella de voz del entrevistador»: comparar el embedding de cada segmento con una huella registrada antes de empezar.

**Wang2023WeSpeaker** — Wang, H., Liang, C., Wang, S., Chen, Z., Zhang, B., Xiang, X., Deng, Y., Qian, Y. (2023). *Wespeaker: A Research and Production oriented Speaker Embedding Learning Toolkit*. IEEE ICASSP 2023. arXiv:2210.17016. https://github.com/wenet-e2e/wespeaker
→ Toolkit y modelos de *embeddings* de hablante. El modelo ResNet34 (versión de pyannote, `pyannote/wespeaker-voxceleb-resnet34-LM`) es el extractor de la huella del entrevistador y del agrupamiento en línea en 1.2 (ADR-007).

**Silero2024** — Silero Team (2024). *Silero VAD: pre-trained enterprise-grade Voice Activity Detector (VAD), Number Detector and Language Classifier*. Repositorio de GitHub, licencia MIT. https://github.com/snakers4/silero-vad
→ Detector de voz ligero (≈ 1 ms por bloque en CPU) que usan la línea base de ASR por enunciados (ADR-006) y la diarización en línea (ADR-007). Va incluido en faster-whisper.

## T3 · Resumen de diálogos y reuniones; ventana de contexto

**Rennard2023** — Rennard, V., Shang, G., Hunter, J., Vazirgiannis, M. (2023). *Abstractive Meeting Summarization: A Survey*. Transactions of the ACL, 11, 861-884.
→ Revisión del resumen de reuniones: por qué es más difícil que resumir textos (disfluencias, varios hablantes, información dispersa) y cómo se evalúa. Marco del capítulo de resumen progresivo.

**Zhong2021** — Zhong, M. et al. (2021). *QMSum: A New Benchmark for Query-based Multi-domain Meeting Summarization*. Proceedings of NAACL 2021.
→ Resumen de reuniones **guiado por consulta**: muy cercano a nuestro caso, donde el resumen debe servir a temas concretos del guion.

**Zhang2022** — Zhang, Y. et al. (2022). *Summ^N: A Multi-Stage Summarization Framework for Long Input Dialogues and Documents*. Proceedings of ACL 2022, pp. 1592-1604. DOI: 10.18653/v1/2022.acl-long.112.
→ Resume diálogos largos por etapas (trocear → resumir → resumir los resúmenes) **manteniendo fijo el tamaño de entrada del modelo**. Es la justificación académica directa de nuestro resumen por bloques + resumen global acumulado sin reenviar toda la transcripción.

**Wu2021** — Wu, J., Ouyang, L., Ziegler, D. M., Stiennon, N., Lowe, R., Leike, J., Christiano, P. (2021). *Recursively Summarizing Books with Human Feedback*. arXiv:2109.10862.
→ Resumen **recursivo** de textos muy largos. Refuerza la idea de resumir incrementalmente y analiza qué información se pierde en cada nivel.

**Liu2024** — Liu, N. F., Lin, K., Hewitt, J., Paranjape, A., Bevilacqua, M., Petroni, F., Liang, P. (2024). *Lost in the Middle: How Language Models Use Long Contexts*. Transactions of the ACL, 12, 157-173.
→ Demuestra que los LLM aprovechan peor la información situada en mitad de contextos largos. Argumento clave para **no** meter toda la transcripción en el prompt aunque quepa: mejor un contexto corto y seleccionado.

**Packer2023** — Packer, C., Wooders, S., Lin, K., Fang, V., Patil, S. G., Stoica, I., Gonzalez, J. E. (2023). *MemGPT: Towards LLMs as Operating Systems*. arXiv:2310.08560.
→ Gestión jerárquica de memoria para LLM (contexto activo + memoria externa recuperable). Inspira el diseño «resumen acumulado en el prompt + resúmenes de bloque en el RAG».

## T4 · Generación aumentada por recuperación (RAG) y *prompt chaining*

**Lewis2020** — Lewis, P. et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. Advances in NeurIPS 33. arXiv:2005.11401.
→ Artículo original de **RAG**: combinar un recuperador de fragmentos con un generador. Fundamenta la recuperación de fragmentos del guion, la biografía o el CV en cada bloque.

**Gao2023** — Gao, Y. et al. (2023). *Retrieval-Augmented Generation for Large Language Models: A Survey*. arXiv:2312.10997.
→ Revisión de técnicas RAG actuales: troceado (*chunking*), embeddings, re-ranking y evaluación. Guía para las decisiones de la tarjeta 3.3.

**Wu2022** — Wu, T., Terry, M., Cai, C. J. (2022). *AI Chains: Transparent and Controllable Human-AI Interaction by Chaining Large Language Model Prompts*. Proceedings of CHI 2022. DOI: 10.1145/3491102.3517582.
→ Define el **encadenamiento de prompts**: dividir una tarea compleja en pasos, cada uno con su prompt. En su estudio con 20 personas, encadenar mejoró la calidad, la transparencia y el control. Es la base de nuestra cadena de 5 pasos (resumir → detectar → consultar → generar → filtrar) y de la trazabilidad de las sugerencias.

**Wei2022** — Wei, J. et al. (2022). *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models*. Advances in NeurIPS 35. arXiv:2201.11903.
→ Razonamiento paso a paso dentro de un prompt. Se contrasta con el encadenamiento externo: la cadena externa da pasos intermedios verificables y registrables en el log.

## T5 · Alucinaciones y evaluación de resúmenes

**Ji2023** — Ji, Z. et al. (2023). *Survey of Hallucination in Natural Language Generation*. ACM Computing Surveys, 55(12), 1-38. arXiv:2202.03629.
→ Taxonomía de alucinaciones (intrínsecas/extrínsecas) y métodos de medición y mitigación. Marco de la tarjeta 4.3.

**Maynez2020** — Maynez, J., Narayan, S., Bohnet, B., McDonald, R. (2020). *On Faithfulness and Factuality in Abstractive Summarization*. Proceedings of ACL 2020.
→ Demuestra que los resúmenes abstractivos introducen con frecuencia información no presente en la fuente y que ROUGE no lo detecta. Justifica medir la **fidelidad** aparte de ROUGE.

**Laban2022** — Laban, P., Schnabel, T., Bennett, P. N., Hearst, M. A. (2022). *SummaC: Re-Visiting NLI-based Models for Inconsistency Detection in Summarization*. Transactions of the ACL, 10, 163-177.
→ Detecta inconsistencias comparando cada frase del resumen con la fuente mediante inferencia (NLI). Candidato para el control automático de alucinaciones (4.3).

**Min2023** — Min, S. et al. (2023). *FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation*. Proceedings of EMNLP 2023. arXiv:2305.14251.
→ Descompone un texto en afirmaciones atómicas y comprueba cada una frente a la fuente. Inspira la métrica «tasa de alucinación por resumen».

**Zheng2023** — Zheng, L. et al. (2023). *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*. Advances in NeurIPS 36 (Datasets and Benchmarks). arXiv:2306.05685.
→ Valida usar un LLM como evaluador (**LLM-as-a-judge**) y documenta sus sesgos. Fundamenta su uso en la evaluación cuantitativa (6.1) con las debidas cautelas.

**Lin2004** — Lin, C.-Y. (2004). *ROUGE: A Package for Automatic Evaluation of Summaries*. Text Summarization Branches Out (ACL Workshop).
→ Métrica clásica de solapamiento léxico para resúmenes; la pide el cliente.

**Zhang2020** — Zhang, T., Kishore, V., Wu, F., Weinberger, K. Q., Artzi, Y. (2020). *BERTScore: Evaluating Text Generation with BERT*. Proceedings of ICLR 2020. arXiv:1904.09675.
→ Métrica de similitud semántica con embeddings contextuales; complementa a ROUGE cuando el resumen parafrasea.

## Métricas y herramientas de evaluación de audio

**Bredin2017** — Bredin, H. (2017). *pyannote.metrics: a toolkit for reproducible evaluation, diagnostic, and error analysis of speaker diarization systems*. Proceedings of Interspeech 2017.
→ Herramienta y definición formal del **DER** (falsa alarma + voz perdida + confusión). Se usará en el banco de evaluación (1.3).

**Carletta2005** — Carletta, J. et al. (2005). *The AMI Meeting Corpus: A Pre-Announcement*. Machine Learning for Multimodal Interaction (MLMI 2005), LNCS 3869, pp. 28-39.
→ Corpus de reuniones de referencia para ASR, diarización y resumen. Útil como punto de comparación de las métricas de nuestro dataset propio.

---

## Pendiente de ampliar
- Normativa: Reglamento (UE) 2016/679 (RGPD) y LOPDGDD (Ley Orgánica 3/2018) para el capítulo de privacidad.
- Referencias sobre entrevista semiestructurada en investigación cualitativa, para describir el escenario 3 del dataset.
