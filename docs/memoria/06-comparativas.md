# 6. Comparativas y justificación del stack

> Borrador · Sprint 1 (tarjeta 1.8) · Fuente: `docs/tfg/DECISIONES.md` (ADR-001 a ADR-005) y `docs/tfg/experimentos/`

El enunciado exige justificar cada decisión tecnológica comparando al menos dos o tres opciones (RNF-15). Cada decisión se ha registrado como un ADR (*Architecture Decision Record*) con su contexto, alternativas, criterios, comparativa, decisión y consecuencias. Cuando un criterio se ha podido medir, la cifra remite a su experimento; cuando no, se indica que la valoración se basa en la documentación oficial.

## 6.1. Entorno de ejecución (ADR-001)

**Contexto.** En el equipo de referencia (Windows 11, RTX 2060) PyTorch con CUDA no se puede cargar: Smart App Control bloquea sus DLL (`WinError 4551`). No admite excepciones, y desactivarlo es irreversible sin reinstalar Windows. El autor no quiere modificar la configuración de seguridad del sistema y pide una solución válida para cualquier sistema.

**Alternativas.**

1. Desactivar Smart App Control y ejecutar en nativo → descartada por el autor (cambia la seguridad del sistema de forma irreversible).
2. Ejecutar solo en CPU en nativo → descartada: las DLL de PyTorch CPU tampoco están garantizadas frente a Smart App Control, y en CPU solo es viable Whisper *small* (ver experimento 2026-12-12, «Diferencia GPU / CPU»).
3. **Contenedor Linux (Docker) con acceso a GPU** → elegida.

**Decisión.** Los modelos (ASR, diarización y, previsiblemente, el LLM) se ejecutan en contenedores Docker basados en Linux; con GPU NVIDIA usan CUDA (`--gpus all`, Docker Desktop + WSL2 en Windows), y sin ella caen a CPU.

**Consecuencias.** + entorno reproducible y versionado (Dockerfile), + mismo comportamiento en cualquier sistema, + la imagen sirve de base para el backend definitivo. − Requiere Docker Desktop; − la primera construcción descarga unos 4-5 GB; − el acceso al micrófono desde el contenedor no es directo en Windows, así que en la arquitectura (1.6) la captura de audio irá en el cliente y se enviará al backend por red. **Confirmado con medidas (14/12/2026):** en Docker con la RTX 2060, RTF total 0,077 (turbo + pyannote); en CPU, pyannote supera 2,8 de RTF. Ver experimento 2026-12-12.

## 6.2. Lenguaje (ADR-002)

**Contexto.** El sistema combina ASR en streaming, diarización, LLM local, embeddings y una interfaz. El enunciado recomienda Python y pide justificarlo.

| Criterio | Python 3.12 | TypeScript | C# / .NET | Fuente |
|---|---|---|---|---|
| ASR candidatos de 1.1 | Todos | Solo vía servicio | Parcial (Whisper.net, Vosk) | Documentación de cada proyecto |
| Diarización candidata de 1.2 | Todas (pyannote, diart, NeMo) | Ninguna | Ninguna nativa | Ídem |
| Métricas WER / DER estándar | jiwer, pyannote.metrics | Implementación propia | Implementación propia | Ídem |
| Rendimiento | Suficiente: el cómputo pesado está en C++/CUDA (CTranslate2, PyTorch). PoC: RTF 0,077 | — | — | experimento 2026-12-12 |
| Funcionamiento en el equipo de referencia | Comprobado (Docker, ADR-001) | — | — | experimento 2026-12-12 |

**Decisión.** Python 3.12. Es la única opción con acceso directo a todos los candidatos que hay que comparar y a las métricas estándar, y la PoC ya demostró que el rendimiento es suficiente porque el cómputo intensivo se hace en bibliotecas nativas. Se fija la versión 3.12 (y no 3.13) porque es la que usan la imagen Docker y las ruedas de PyTorch con CUDA validadas en la PoC.

**Consecuencias.** + un solo lenguaje para backend, modelos y evaluación; + prototipado rápido. − El GIL obliga a ejecutar el cómputo pesado en hilos que liberan el GIL (CTranslate2 y PyTorch lo hacen) o en procesos; el orquestador lo tiene en cuenta (ARQUITECTURA §4). − La interfaz se escribe aparte en HTML/JS (ADR-005).

## 6.3. Base de datos relacional (ADR-003)

**Contexto.** Hay que guardar el estado exacto de cada entrevista: participantes, documentos, temas, segmentos, bloques, sugerencias, log y consentimientos. Es una aplicación de un solo usuario en un portátil. Una entrevista de 20 minutos produce unos cientos de segmentos.

| Criterio | SQLite | PostgreSQL | DuckDB |
|---|---|---|---|
| Servicio adicional | No (un fichero) | Sí (servidor o contenedor) | No (un fichero) |
| Transacciones ACID y claves foráneas | Sí (activando `PRAGMA foreign_keys`) | Sí | Sí |
| Escrituras pequeñas y frecuentes (un segmento cada pocos segundos) | Adecuada (modo WAL) | Adecuada | Pensada para analítica por lotes |
| Vectores en el mismo sistema | Sí, con sqlite-vec (ADR-004) | Sí, con pgvector | Extensión VSS experimental |
| Copia de seguridad / borrado | Copiar o borrar un fichero; `DELETE` en cascada | Volcado del servidor | Copiar un fichero |

**Decisión.** SQLite, accedida mediante SQLAlchemy 2.x. Cubre de sobra el volumen de un solo usuario, no añade ningún servicio, cabe en el volumen de datos del contenedor y admite vectores con sqlite-vec en el mismo fichero. SQLAlchemy desacopla el código del motor: migrar a PostgreSQL solo cambiaría la URL de conexión y el adaptador vectorial.

**Consecuencias.** + cero administración; + el modelo de datos es portable. − Un solo escritor a la vez: suficiente aquí, porque solo escribe el backend. − Hay que activar explícitamente las claves foráneas y el modo WAL (se hace al abrir la conexión).

## 6.4. Base vectorial (ADR-004)

**Contexto.** El RAG indexa fragmentos de los documentos de preparación y resúmenes de bloque, y recupera los más relevantes en cada bloque. El volumen por entrevista es de cientos o pocos miles de vectores.

| Criterio | sqlite-vec | Chroma | LanceDB |
|---|---|---|---|
| Consulta k=5 filtrada (mediana) | **0,37-0,57 ms** | 4,6-5,6 ms | 5,9-6,6 ms |
| Recall@5 | 1,00 (exacta) | 0,999-1,00 | 1,00 |
| Borrado de una entrevista | 29-30 ms | 102-125 ms | **2,6-2,8 ms** |
| Paquetes instalados | **2** | 84 | 16 |
| Almacenes que gestionar | **1 (el mismo `.db`)** | 2 | 2 |
| Madurez | Versión 0.x (riesgo de cambios de API) | Estable, muy extendida | Activa, versión 0.x |

**Decisión.** Sqlite-vec. Los tres motores responden en milisegundos, así que el rendimiento no decide. Lo que decide es que sqlite-vec guarda los vectores en la misma base que los datos relacionales: un único fichero que copiar o cifrar, y un borrado de entrevista transaccional (relacional + vectores). Además añade una sola dependencia. El riesgo de su versión 0.x queda acotado por el puerto `AlmacenVectorial`: cambiar a LanceDB o Chroma solo requiere otro adaptador.

**Consecuencias.** + simplicidad y coherencia de datos; + búsqueda exacta. − La búsqueda es por fuerza bruta (sin índice aproximado): suficiente hasta cientos de miles de vectores, muy por encima de este proyecto. − Requiere que el SQLite de Python permita cargar extensiones (sí en la imagen Docker basada en Debian).

## 6.5. Interfaz y canal en tiempo real (ADR-005)

**Contexto.** La interfaz tiene seis vistas; la vista en directo debe leerse de un vistazo (letra grande tipo teleprompter) y actualizarse sin bloquearse. Por ADR-001, los modelos se ejecutan en un contenedor Linux, que en Windows no accede al micrófono ni muestra ventanas.

| Criterio | FastAPI + web | PySide6 | Flet | Fuente |
|---|---|---|---|---|
| Encaje con el backend en Docker | Natural: el contenedor publica un puerto | La interfaz correría nativa en Windows y necesitaría igualmente un canal de red con el backend | Ídem | ADR-001 |
| Micrófono | `getUserMedia` en el navegador (contexto seguro en `localhost`), con selección de dispositivo | Nativo (Qt Multimedia) | Limitado | Documentación |
| Tipografía grande y temas | CSS completo | Qt Style Sheets | Widgets Flutter | Documentación |
| Multiidioma | Catálogos JSON en el cliente | Qt Linguist | Manual | Documentación |
| Riesgo con Smart App Control | Ninguno (el navegador ya es de confianza) | DLL de Qt en un entorno virtual: no comprobado | Binario Flutter: no comprobado | experimento 2026-12-12 |
| Latencia del canal | Ida y vuelta 0,10 ms (mediana), 0,63 ms (p95) | Señales en proceso (despreciable) | Canal interno | experimento 2026-12-14 |

**Decisión.** Backend FastAPI con interfaz web local y canal WebSocket. Es la única opción que encaja de forma natural con la ejecución en Docker: el navegador captura el micrófono y muestra la interfaz, y el contenedor hace el cómputo. El canal medido consume menos del 0,1 % del presupuesto de latencia. Además, el backend queda totalmente desacoplado de la interfaz mediante un esquema de mensajes versionado (`src/asistente/ui/mensajes.py`, ARQUITECTURA §6).

**Consecuencias.** + interfaz y backend independientes y probables por separado; + sin instalación en Windows aparte de Docker. − La interfaz se escribe en HTML/CSS/JS: se usará JavaScript sin *framework* o uno ligero, para no añadir una cadena de compilación. − El audio viaja del navegador al backend (PCM de 100 ms, unos 32 kB/s): despreciable en `localhost`.

## 6.6. Motor de ASR en *streaming* (ADR-006)

**Contexto.** El sistema debe transcribir en castellano mientras se habla. Debe ofrecer un texto parcial rápido y un texto confirmado estable con una latencia media de 3 s como máximo (RNF-04). Todo ello en el equipo de referencia y compartiendo la GPU con la diarización y, más adelante, con el LLM. Whisper [Radford2023] es el modelo abierto más robusto en castellano, pero no está diseñado para *streaming* (transcripción en flujo continuo): procesa ventanas completas de audio.

**Método.** Se han comparado seis configuraciones con el banco de evaluación (tarjeta 1.3) sobre tres fragmentos revisados a mano, uno de cada escenario: E02, E05 y E07, 40 min en total.
- La calidad se mide con el WER.
- La latencia se mide «consciente del cómputo»: el instante en que habría salido cada texto si el audio llegase en directo, reconstruido con el tiempo de cálculo medido [Machacek2023].
- La configuración elegida se confirmó después en tiempo real, con la diarización funcionando a la vez.

Detalle y comandos: `experimentos/2026-12-17_asr_y_diarizacion_streaming.md`.

| Criterio | VAD + Whisper turbo por enunciado | LocalAgreement-2 + Whisper turbo | LocalAgreement-2 + Whisper small | LocalAgreement-2 + Whisper large-v3 | Vosk es-0.42 (CPU) | Vosk small (CPU) |
|---|---|---|---|---|---|---|
| WER global | **15,0 %** | 15,5 % | 29,8 % | 26,2 % | 29,6 % | 40,4 % |
| Latencia del texto confirmado, media / p90 | 5,1 / 11,0 s | **1,9 / 2,4 s** | 4,4 / 10,0 s | 30 / 54 s | 2,5 / 3,4 s | 1,1 / 1,4 s |
| Texto parcial | No | 0,7 s | 3,0 s | 29 s | 0,1 s | 0,02 s |
| Cómputo (RTF) | 0,07 | 0,42 | 0,57 | 0,94 | 0,24 | 0,06 |
| Memoria | 2,0 GB de VRAM | 2,4 GB de VRAM | 1,3 GB de VRAM | 4,7 GB de VRAM | 4,4 GB de RAM | 0,9 GB de RAM |

**Decisión.** Whisper large-v3-turbo con la política LocalAgreement-2 [Machacek2023], sobre faster-whisper en GPU.
- **Cómo funciona.** Cada segundo se vuelve a transcribir un búfer de hasta 15 s y solo se confirman las palabras en las que coinciden dos transcripciones seguidas.
- **Por qué se elige.** Es la única configuración que une una calidad prácticamente igual a la mejor (15,5 % frente a 15,0 %) con el requisito de latencia. La segmentación por enunciados es la más sencilla y la más precisa, pero confirma el texto al final de cada frase: 5,1 s de media y hasta 15 s en monólogos.
- **Confirmación en tiempo real.** Con la diarización en marcha, la latencia por palabra fue de 2,56 s de media y 3,74 s en el percentil 90, con un WER del 16,3 %.
- **Descartadas:**
  - large-v3 no cabe en tiempo real en este hardware (RTF 0,94);
  - small es peor y más lento;
  - Vosk [Povey2011] duplica el WER con acento y ruido.

**Aprendizaje.** La primera implementación de LocalAgreement daba un WER del 22,5 % porque borraba tramos de 4-7 palabras. Se le pasaba a Whisper como contexto texto que seguía dentro del audio y Whisper dejaba de transcribirlo. Al limitar el contexto a lo que ya había salido del búfer, el WER bajó al 15,5 %. El caso muestra la importancia de inspeccionar los errores, y no solo la cifra global, antes de descartar un enfoque.

**Consecuencias.**
- \+ Texto parcial en menos de un segundo y confirmado en menos de 3 s.
- − El ASR ocupa ≈ 42 % de la GPU y 2,4 GB de VRAM, así que la carga del LLM (tarjeta 3.2) habrá que vigilarla.
- − Hay picos aislados de latencia de hasta 16 s.
- − Las referencias se pre-anotaron con Whisper, lo que podría favorecer a esta familia. La diferencia con Vosk es demasiado grande para explicarse solo por ese sesgo.
- Umbral de RNF-07: WER ≤ 20 %.

## 6.7. Diarización en línea (ADR-007)

**Contexto.** La aplicación necesita saber en directo qué rol habla, no solo separar voces: las sugerencias son para el entrevistador y los resúmenes se hacen por rol. Las reglas basadas en el contenido no son fiables. «Quien más pregunta» falló en 4 de 10 fragmentos, y «quien menos habla» falla en las entrevistas técnicas donde el entrevistador explica más (E08 y E10).

**Alternativas.**
- **Verificación contra la huella del entrevistador** (RF-04), registrada con 15 s de su voz. Usa *embeddings* WeSpeaker [Wang2023WeSpeaker] sobre ventanas de 1,5 s cada 0,5 s, en la línea de [Wan2018].
- **Agrupamiento incremental sin registro previo.** Es el enfoque de diart [Coria2021], reimplementado porque diart 0.9.2 no es compatible con las versiones actuales de NumPy y pyannote.
- **pyannote community-1 sobre la grabación completa** [Bredin_community1_2025], como cota superior no en línea.
- **Streaming Sortformer** [Medennikov2025] queda como trabajo futuro: requiere una imagen aparte con NeMo.

| Criterio | Huella | Huella + control de ganancia | Agrupamiento | pyannote offline |
|---|---|---|---|---|
| DER medio | 17,8 % | **16,6 %** | 17,5 % | 17,8 % |
| Acierto de rol | 85,1 % | **86,4 %** | 80,0 % | 84,0 % |
| Latencia | 0,5 s | 0,5 s | 0,5 s | al terminar |
| VRAM | 0,5 GB | 0,5 GB | 0,5 GB | 2,8 GB |

**Decisión.** Verificación contra la huella del entrevistador, con control automático de ganancia.
- **Ventajas.** Ofrece el mejor DER y el mejor acierto de rol, por encima incluso de la cota offline, porque no necesita deducir quién es quién. Lo hace con 0,5 s de retraso y un coste de cómputo mínimo (RTF 0,02).
- **Control de ganancia.** Mejora sobre todo el fragmento con el entrevistador por videollamada (E07: DER del 28,3 % al 25,3 %).
- **Prueba en tiempo real junto al ASR.** Mantiene un DER del 16,6 % y un acierto de rol del 86,4 %.

**Consecuencias.**
- \+ Roles fiables desde el primer segundo.
- − El entrevistador debe grabar su voz antes de empezar.
- − No distingue a un tercer participante.
- − El error dominante es la voz no detectada (5-17 %), no la confusión entre hablantes. Es la vía de mejora.
- La huella del banco se tomó de la propia grabación, lo que es algo optimista; se comprobará con usuarios.
- Umbrales de RNF-08: DER ≤ 20 % y acierto de rol ≥ 80 %.

## 6.8. LLM, embeddings, criterio de bloque y detección de alucinaciones

[PENDIENTE: tarjetas 3.2, 3.3, 4.1 y 4.3.]
