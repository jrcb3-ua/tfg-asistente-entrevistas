# Especificaciones del TFG

> Última actualización: 2026-12-17 · Tarjeta 0.4
> Fuentes: enunciado del cliente (`D:\TFG\Materiales\AsistenteEntrevistasTiempoReal.pdf`), esquema de arquitectura (`esquema_funcionamiento.svg`) y tablero de Trello «TFG - Jose Ramon».

## Cómo leer este documento

- Cada requisito tiene un **ID estable** (`RF-xx` funcional, `RNF-xx` no funcional) que no se reutiliza nunca.
- **Estado:** `Pendiente`, `En curso`, `Parcial`, `Cumplido` o `Descartado`. Lo actualizan las skills `tfg-feature` y `tfg-verify`.
- **Evidencia:** cómo se comprobará: `Test` (prueba automática), `Experimento` (resultado medido en `docs/tfg/experimentos/`), `Revisión manual` o `Documento`.
- **Tarjeta:** tarjeta de Trello que lo implementa. Cada tarjeta lleva también estos IDs en su campo «Requisitos».
- Los umbrales que dependen de mediciones todavía no hechas se marcan como **«umbral por fijar tras ADR-xxx»** en lugar de inventarlos.

## Alcance

**Qué hace el sistema.** Es una aplicación local que se ejecuta en el portátil del entrevistador y se usa desde su navegador (ADR-005), y que, durante una entrevista:
1. captura el audio del micrófono;
2. lo transcribe en local en tiempo real e identifica quién habla;
3. agrupa la conversación en bloques y los resume de forma progresiva sin desbordar la ventana de contexto del LLM;
4. sugiere preguntas de seguimiento trazables, combinando lo dicho con la documentación previa (guion, biografía, CV, notas) recuperada por RAG;
5. lleva la cuenta de los temas del guion cubiertos y pendientes.

Al terminar, permite revisar, editar y exportar la transcripción y el resumen. Incluye un módulo de evaluación sobre un dataset propio de 10 entrevistas.

**Fuera de alcance:**
- Implementar un proveedor en la nube real: solo se deja un conector de ejemplo desactivado que demuestra el desacoplamiento.
- Entrevistas con más de dos roles: el sistema distingue al menos entrevistador y entrevistado; más hablantes es opcional.
- Traducción simultánea, aplicación móvil, uso multiusuario o en servidor.
- Unirse a videollamadas (Zoom, Teams, Meet) como un bot: la entrada es el micrófono local o un fichero.

## Resumen de requisitos

| ID | Requisito | Prioridad | Estado | Evidencia | Tarjeta |
|----|-----------|-----------|--------|-----------|---------|
| RF-01 | Crear entrevista con título, tipo, fecha e idioma | Alta | Pendiente | Test | 3.1 |
| RF-02 | Listar entrevistas y filtrarlas por estado | Alta | Pendiente | Test | 3.1 |
| RF-03 | Gestionar participantes de una entrevista | Alta | Pendiente | Test | 3.1 |
| RF-04 | Registrar y reutilizar la huella de voz del entrevistador | Media | Pendiente | Test | 2.2 |
| RF-05 | Subir documentos de preparación PDF, DOCX y TXT | Alta | Pendiente | Test | 3.3, 3.4 |
| RF-06 | Trocear e indexar los documentos en un RAG local | Alta | Pendiente | Test + Experimento | 3.3 |
| RF-07 | Extraer temas y preguntas a priori con revisión del usuario | Alta | Pendiente | Test | 3.4 |
| RF-08 | Definir y editar manualmente los temas a cubrir | Alta | Pendiente | Test | 3.4 |
| RF-09 | Capturar audio de un micrófono seleccionable | Alta | Pendiente | Test + Revisión manual | 2.1 |
| RF-10 | Usar un fichero de audio como fuente simulada en tiempo real | Alta | Cumplido | Test | 1.3 |
| RF-11 | Transcribir en streaming con texto parcial y confirmado | Alta | Pendiente | Test + Experimento | 2.1 |
| RF-12 | Diarizar en directo distinguiendo entrevistador y entrevistado | Alta | Pendiente | Test + Experimento | 2.2 |
| RF-13 | Generar y guardar segmentos con hablante, tiempos, texto y confianza | Alta | Pendiente | Test | 2.3 |
| RF-14 | Guardar el audio original solo con consentimiento explícito | Alta | Pendiente | Test | 2.1, 5.5 |
| RF-15 | Detectar bloques conversacionales con un criterio configurable | Alta | Pendiente | Test + Experimento | 4.1 |
| RF-16 | Resumir cada bloque al cerrarse | Alta | Pendiente | Test | 4.1 |
| RF-17 | Mantener un resumen global acumulado con entrada acotada | Alta | Pendiente | Test | 4.1 |
| RF-18 | Indexar los resúmenes de bloque en el RAG | Media | Pendiente | Test | 4.1 |
| RF-19 | Generar 2-3 sugerencias por bloque mediante una cadena de prompts | Alta | Pendiente | Test | 4.2 |
| RF-20 | Justificar cada sugerencia de forma trazable | Alta | Pendiente | Test | 4.2 |
| RF-21 | Filtrar sugerencias repetidas o ya respondidas | Alta | Pendiente | Test | 4.2 |
| RF-22 | Actualizar el estado de los temas del guion | Alta | Pendiente | Test | 4.2 |
| RF-23 | Registrar en un log todas las sugerencias y su estado | Alta | Pendiente | Test | 4.2 |
| RF-24 | Detectar y marcar afirmaciones no respaldadas en los resúmenes | Alta | Pendiente | Test + Experimento | 4.3 |
| RF-25 | Generar el resumen final de la entrevista | Alta | Pendiente | Test | 5.3 |
| RF-26 | Mostrar las preguntas sugeridas en grande y sin opción de ocultarlas | Alta | Pendiente | Test + Revisión manual | 5.1 |
| RF-27 | Fijar, marcar como usada o descartar una sugerencia | Alta | Pendiente | Test | 5.1 |
| RF-28 | Mostrar u ocultar la justificación de las sugerencias | Media | Pendiente | Test | 5.1 |
| RF-29 | Mostrar la transcripción en vivo en pequeño y poder ocultarla | Alta | Pendiente | Test | 2.4, 5.1 |
| RF-30 | Panel lateral de guion con checks que se abre y cierra en un clic | Alta | Pendiente | Test + Revisión manual | 5.1 |
| RF-31 | Editar texto y hablante de la transcripción tras la entrevista | Alta | Pendiente | Test | 5.4 |
| RF-32 | Editar el resumen final | Media | Pendiente | Test | 5.4 |
| RF-33 | Exportar el informe a PDF, DOCX y TXT | Alta | Pendiente | Test | 5.4 |
| RF-34 | Configurar el idioma de la interfaz y de la transcripción | Media | Pendiente | Test | 5.2 |
| RF-35 | Seleccionar el micrófono | Alta | Pendiente | Test | 5.2 |
| RF-36 | Seleccionar los modelos de ASR y LLM | Media | Pendiente | Test | 5.2 |
| RF-37 | Configurar el estilo de las preguntas y el criterio de bloque | Media | Pendiente | Test | 5.2 |
| RF-38 | Calcular WER, DER y latencia sobre el dataset | Alta | Cumplido | Test + Experimento | 1.3, 6.1 |
| RF-39 | Calcular métricas de resumen, alucinación, coste y cobertura de temas | Alta | Pendiente | Experimento | 6.1 |
| RF-40 | Vista de Evaluación para lanzar la evaluación y ver métricas | Media | Pendiente | Test + Revisión manual | 6.1 |
| RF-41 | Exigir el registro de consentimiento antes de iniciar una sesión | Alta | Pendiente | Test | 5.5 |
| RF-42 | Proteger el acceso con contraseña | Alta | Pendiente | Test | 5.5 |
| RF-43 | Borrar por completo los datos de una entrevista | Media | Parcial | Test | 5.5 |
| RNF-01 | Todo el procesamiento es local por defecto | Alta | Pendiente | Test | 1.4, 6.1 |
| RNF-02 | Los proveedores (ASR, diarización, LLM, embeddings, BD vectorial) son intercambiables por configuración | Alta | Parcial | Test | 1.4, 3.2 |
| RNF-03 | Conector en la nube de ejemplo, desactivado por defecto y con aviso de privacidad | Media | Pendiente | Test + Revisión manual | 3.2 |
| RNF-04 | Latencia del texto confirmado ≤ 3 s de media | Alta | Parcial | Experimento | 1.1, 2.1, 2.4 |
| RNF-05 | El LLM no bloquea la transcripción | Alta | Cumplido | Test | 1.4, 2.3 |
| RNF-06 | Presupuesto de tokens acotado por llamada al LLM | Alta | Pendiente | Test + Experimento | 4.1 |
| RNF-07 | Calidad de transcripción (WER) dentro del umbral | Alta | Parcial | Experimento | 1.1, 6.1 |
| RNF-08 | Calidad de diarización (DER) dentro del umbral | Alta | Parcial | Experimento | 1.2, 6.1 |
| RNF-09 | Tasa de alucinación medida y dentro del umbral | Alta | Pendiente | Experimento | 4.3, 6.1 |
| RNF-10 | Interfaz en castellano preparada para varios idiomas | Media | Pendiente | Test | 1.5, 5.2 |
| RNF-11 | La vista en directo se lee de un vistazo | Alta | Pendiente | Revisión manual | 1.5, 5.1 |
| RNF-12 | Los datos sensibles y secretos nunca entran en el repositorio | Alta | Cumplido | Revisión manual + Test | 1.6 |
| RNF-13 | Contraseñas guardadas con hash seguro | Alta | Pendiente | Test | 5.5 |
| RNF-14 | Instalación reproducible y suite de tests ejecutable | Alta | Cumplido | Test | 1.6 |
| RNF-15 | Toda decisión tecnológica está justificada con un ADR | Alta | Parcial | Documento | 1.1, 1.2, 1.4, 1.5, 3.2 |
| RNF-16 | Funciona en Windows en el equipo de referencia | Alta | Parcial | Experimento | 0.3, 6.1 |
| RNF-17 | Una entrevista de 20 min no agota la memoria del equipo de referencia | Media | Pendiente | Experimento | 6.1 |
| RNF-18 | Evaluación cualitativa con rúbrica humana | Alta | Pendiente | Documento | 6.2 |
| RNF-19 | Dataset de 10 fragmentos catalogado y con licencia | Alta | Parcial | Documento | 0.5, 1.7, 2.5 |

---

## Requisitos funcionales

### Inicio: entrevistas y participantes

### RF-01 · Crear entrevista
- **Descripción:** el usuario crea una entrevista indicando título, tipo (periodística, RRHH, investigación u otro), fecha e idioma. Se crea en estado *preparada*.
- **Evidencia:** Test · **Tarjeta:** 3.1
- **Criterios de aceptación:**
  - [ ] Una entrevista creada con los 4 campos queda guardada en BD con estado `preparada`.
  - [ ] No se puede guardar sin título ni tipo (validación con mensaje claro).

### RF-02 · Listar y filtrar entrevistas
- **Descripción:** la vista de Inicio lista las entrevistas y permite filtrarlas por estado (*preparada*, *en curso*, *finalizada*).
- **Evidencia:** Test · **Tarjeta:** 3.1
- **Criterios de aceptación:**
  - [ ] Con entrevistas en los tres estados, cada filtro devuelve solo las de ese estado.
  - [ ] El estado cambia a *en curso* al iniciar la sesión y a *finalizada* al terminarla (lo gobierna el orquestador de 2.3).

### RF-03 · Gestionar participantes
- **Descripción:** cada entrevista tiene participantes con rol (entrevistador o entrevistado) y nombre.
- **Evidencia:** Test · **Tarjeta:** 3.1
- **Criterios de aceptación:**
  - [ ] Se pueden añadir, editar y quitar participantes de una entrevista.
  - [ ] Una entrevista no puede iniciarse sin al menos un entrevistador y un entrevistado.

### RF-04 · Huella de voz del entrevistador
- **Descripción:** antes de empezar, el entrevistador puede grabar unos segundos de voz. El sistema calcula y guarda su huella (embedding) y la usa para etiquetar sus intervenciones.
- **Evidencia:** Test · **Tarjeta:** 2.2
- **Criterios de aceptación:**
  - [ ] Una grabación guiada de entre 10 y 20 s produce un embedding que se guarda asociado al participante.
  - [ ] La huella guardada se reutiliza en sesiones posteriores sin volver a grabar.

### Preparación: documentos y contexto

### RF-05 · Subir documentos de preparación
- **Descripción:** se asocian a la entrevista documentos PDF, DOCX y TXT (guion, biografía, CV, notas).
- **Evidencia:** Test · **Tarjetas:** 3.3, 3.4
- **Criterios de aceptación:**
  - [ ] Se extrae el texto de un fichero de prueba de cada formato sin errores.
  - [ ] Un formato no admitido se rechaza con un mensaje, sin bloquear la aplicación.

### RF-06 · Indexar documentos en un RAG local
- **Descripción:** el texto se trocea con una estrategia justificada, se convierte en embeddings con un modelo local y se indexa en una base vectorial local con metadatos (entrevista, documento, posición).
- **Evidencia:** Test + Experimento · **Tarjeta:** 3.3
- **Criterios de aceptación:**
  - [ ] Las búsquedas de una entrevista solo devuelven fragmentos de esa entrevista.
  - [ ] En un conjunto de consultas de prueba sobre el material del dataset, el fragmento esperado aparece entre los 3 primeros en al menos el 80 % de los casos (umbral revisable tras 3.3).

### RF-07 · Extraer temas y preguntas a priori
- **Descripción:** el LLM local propone, a partir del guion y los documentos, una lista de temas y preguntas iniciales que el usuario revisa antes de guardarla.
- **Evidencia:** Test · **Tarjeta:** 3.4
- **Criterios de aceptación:**
  - [ ] La propuesta se presenta editable y solo se guarda tras la confirmación del usuario.
  - [ ] Los temas guardados quedan en BD con estado `pendiente` y vinculados a la entrevista.

### RF-08 · Editar temas manualmente
- **Descripción:** el usuario puede añadir, editar, reordenar y borrar temas a cubrir.
- **Evidencia:** Test · **Tarjeta:** 3.4
- **Criterios de aceptación:**
  - [ ] Los cambios en los temas se guardan y se ven en el panel lateral de la vista en directo.

### Procesamiento de audio en directo

### RF-09 · Captura de micrófono
- **Descripción:** el sistema captura audio en bloques del dispositivo de entrada elegido.
- **Evidencia:** Test + Revisión manual · **Tarjeta:** 2.1
- **Criterios de aceptación:**
  - [ ] Se listan los dispositivos de entrada disponibles y se captura del elegido a 16 kHz mono.
  - [ ] Si el dispositivo se desconecta, la sesión muestra un aviso en lugar de cerrarse.

### RF-10 · Fuente de audio desde fichero
- **Descripción:** un WAV se reproduce como si fuera el micrófono, respetando el ritmo real, para evaluar y hacer pruebas repetibles.
- **Evidencia:** Test · **Tarjeta:** 1.3
- **Criterios de aceptación:**
  - [x] El mismo fichero produce la misma secuencia de bloques en ejecuciones repetidas.
  - [x] El resto del sistema no distingue entre esta fuente y el micrófono (misma interfaz `FuenteAudio`).
- **Nota de estado:** verificado el 2026-12-14 (`tests/test_evaluacion.py::test_fuente_archivo_es_repetible`, `tests/test_arquitectura.py::test_fakes_cumplen_los_puertos`).


### RF-11 · Transcripción en streaming
- **Descripción:** el ASR local emite texto parcial que se sustituye por texto confirmado, con marcas de tiempo y confianza.
- **Evidencia:** Test + Experimento · **Tarjeta:** 2.1
- **Criterios de aceptación:**
  - [ ] Con la fuente desde fichero se emiten eventos parciales y confirmados, y cada confirmado sustituye a sus parciales.
  - [ ] Cada fragmento confirmado lleva inicio, fin y confianza.

### RF-12 · Diarización en directo
- **Descripción:** se distingue al menos entre entrevistador y entrevistado mientras transcurre la entrevista.
- **Evidencia:** Test + Experimento · **Tarjeta:** 2.2
- **Criterios de aceptación:**
  - [ ] Con un fragmento del dataset, la salida asigna los roles entrevistador y entrevistado.
  - [ ] El DER se calcula con `evaluar` y cumple RNF-08.

### RF-13 · Segmentos persistidos
- **Descripción:** la fusión temporal de ASR y diarización produce segmentos `[hablante, t_ini, t_fin, texto, confianza]` que se guardan en BD.
- **Evidencia:** Test · **Tarjeta:** 2.3
- **Criterios de aceptación:**
  - [ ] Tras una sesión con un fichero de prueba, la BD contiene segmentos ordenados, sin solapes y con todos los campos.
  - [ ] El texto de los segmentos concatenados coincide con el texto confirmado del ASR.

### RF-14 · Audio original solo con consentimiento
- **Descripción:** el audio crudo solo se guarda si el consentimiento de la entrevista incluye la grabación de audio.
- **Evidencia:** Test · **Tarjetas:** 2.1, 5.5
- **Criterios de aceptación:**
  - [ ] Sin ese consentimiento, al terminar la sesión no existe ningún fichero de audio de la entrevista.
  - [ ] Con consentimiento, el audio se guarda en la carpeta de datos (fuera del repositorio).

### Inteligencia: bloques, resúmenes y sugerencias

### RF-15 · Detector de bloques
- **Descripción:** los segmentos se agrupan en bloques conversacionales que se cierran según un criterio configurable (tiempo, número de turnos o cambio de tema). La elección del criterio por defecto se justifica con datos.
- **Evidencia:** Test + Experimento · **Tarjeta:** 4.1
- **Criterios de aceptación:**
  - [ ] Cada criterio cierra bloques según su parámetro (tests con secuencias sintéticas).
  - [ ] Existe un ADR que compara al menos dos criterios sobre el dataset.

### RF-16 · Resumen de bloque
- **Descripción:** al cerrarse un bloque, el LLM genera su resumen con puntos clave, datos concretos (nombres, fechas, cifras) y citas literales relevantes.
- **Evidencia:** Test · **Tarjeta:** 4.1
- **Criterios de aceptación:**
  - [ ] Cada bloque cerrado tiene un resumen guardado con las secciones definidas y vinculado a sus segmentos.
  - [ ] Las citas literales aparecen tal cual en el texto del bloque (comprobación automática).

### RF-17 · Resumen global acumulado
- **Descripción:** tras cada bloque se actualiza un resumen global usando solo el resumen global anterior y el bloque actual, nunca la transcripción completa.
- **Evidencia:** Test · **Tarjeta:** 4.1
- **Criterios de aceptación:**
  - [ ] La entrada de cada llamada contiene únicamente el resumen global anterior, el bloque actual y las instrucciones (comprobado en el log de llamadas).
  - [ ] El resumen global se conserva entre bloques y al finalizar la sesión.

### RF-18 · Resúmenes de bloque en el RAG
- **Descripción:** los resúmenes de bloque se indexan para poder recuperarlos semánticamente en bloques posteriores.
- **Evidencia:** Test · **Tarjeta:** 4.1
- **Criterios de aceptación:**
  - [ ] Una consulta sobre un tema tratado en un bloque anterior recupera su resumen.

### RF-19 · Sugerencias por cadena de prompts
- **Descripción:** al cerrarse un bloque se ejecuta la cadena resumir → detectar temas abiertos, contradicciones o respuestas incompletas → consultar el RAG → generar 2-3 preguntas → filtrar.
- **Evidencia:** Test · **Tarjeta:** 4.2
- **Criterios de aceptación:**
  - [ ] Cada paso de la cadena guarda su entrada y salida en el log.
  - [ ] Se muestran entre 1 y 3 sugerencias por bloque (o ninguna si todas se filtran, sin error).

### RF-20 · Justificación trazable
- **Descripción:** cada sugerencia lleva una justificación breve («mencionó X», «tema del guion pendiente») y al menos una referencia a lo que la origina.
- **Evidencia:** Test · **Tarjeta:** 4.2
- **Criterios de aceptación:**
  - [ ] Cada sugerencia guardada referencia al menos un segmento, tema o fragmento de documento existente en BD.

### RF-21 · Filtrado de repetidas
- **Descripción:** se descartan sugerencias semánticamente iguales a preguntas ya hechas, ya mostradas o sobre temas ya cubiertos.
- **Evidencia:** Test · **Tarjeta:** 4.2
- **Criterios de aceptación:**
  - [ ] En un conjunto de casos preparados (repetidas, parafraseadas y nuevas), se filtran las repetidas y se mantienen las nuevas.

### RF-22 · Estado de los temas del guion
- **Descripción:** cuando un tema se trata en la conversación, pasa de *pendiente* a *cubierto*.
- **Evidencia:** Test · **Tarjeta:** 4.2
- **Criterios de aceptación:**
  - [ ] Con un bloque que trata un tema del guion, ese tema pasa a `cubierto` en BD y en el panel lateral.
  - [ ] El usuario puede corregir manualmente el estado de un tema.

### RF-23 · Log de sugerencias
- **Descripción:** cada sugerencia, su justificación, sus referencias y su estado (*mostrada*, *usada*, *descartada*, *fijada*) se registran siempre, aunque la justificación no se muestre en pantalla.
- **Evidencia:** Test · **Tarjeta:** 4.2
- **Criterios de aceptación:**
  - [ ] Todo cambio de estado de una sugerencia queda registrado con su hora.

### RF-24 · Control de alucinaciones
- **Descripción:** las afirmaciones de los resúmenes no respaldadas por la transcripción se detectan y se marcan o se eliminan.
- **Evidencia:** Test + Experimento · **Tarjeta:** 4.3
- **Criterios de aceptación:**
  - [ ] En un conjunto de resúmenes con errores introducidos a propósito, el detector marca un porcentaje documentado (objetivo ≥ 70 %, revisable tras ADR de 4.3).
  - [ ] Las afirmaciones marcadas se muestran señaladas en la vista de Revisión.

### RF-25 · Resumen final
- **Descripción:** al finalizar se genera un resumen completo a partir del resumen global y de los resúmenes de bloque, con estructura fija: temas tratados, puntos clave, datos concretos, citas y temas pendientes.
- **Evidencia:** Test · **Tarjeta:** 5.3
- **Criterios de aceptación:**
  - [ ] Al finalizar una entrevista de prueba se guarda un resumen final con todas las secciones.
  - [ ] El resumen final pasa por el control de RF-24.

### Interfaz en directo

### RF-26 · Preguntas sugeridas en grande
- **Descripción:** las preguntas sugeridas ocupan la zona principal de la vista en directo, en tipografía grande, se actualizan sin interrumpir y no se pueden ocultar.
- **Evidencia:** Test + Revisión manual · **Tarjeta:** 5.1
- **Criterios de aceptación:**
  - [ ] No existe ningún control que oculte la zona de preguntas.
  - [ ] Una pregunta fijada no se mueve cuando llegan sugerencias nuevas.

### RF-27 · Acciones sobre sugerencias
- **Descripción:** cada sugerencia permite *Fijar*, *Marcar como usada* y *Descartar*.
- **Evidencia:** Test · **Tarjeta:** 5.1
- **Criterios de aceptación:**
  - [ ] Cada acción cambia el estado en BD y en el log (RF-23) sin bloquear la interfaz.

### RF-28 · Justificación visible u oculta
- **Descripción:** la justificación de las sugerencias puede mostrarse u ocultarse en pantalla; siempre se guarda en el log.
- **Evidencia:** Test · **Tarjeta:** 5.1
- **Criterios de aceptación:**
  - [ ] Al ocultarla deja de verse, pero sigue registrándose en el log.

### RF-29 · Transcripción en vivo
- **Descripción:** la transcripción con hablantes se muestra en tamaño pequeño y puede ocultarse y mostrarse.
- **Evidencia:** Test · **Tarjetas:** 2.4, 5.1
- **Criterios de aceptación:**
  - [ ] Se ve el texto parcial y el confirmado con su hablante.
  - [ ] Ocultarla no detiene la transcripción ni su guardado.

### RF-30 · Panel lateral de guion
- **Descripción:** un panel lateral muestra los temas del guion con su check de cubierto o pendiente, y se abre y cierra en un solo clic.
- **Evidencia:** Test + Revisión manual · **Tarjeta:** 5.1
- **Criterios de aceptación:**
  - [ ] Un único clic abre y otro cierra el panel.
  - [ ] Los checks se actualizan en directo cuando cambia el estado de un tema.

### Revisión y exportación

### RF-31 · Editar transcripción
- **Descripción:** en entrevistas finalizadas se puede corregir el texto y el hablante de cada segmento.
- **Evidencia:** Test · **Tarjeta:** 5.4
- **Criterios de aceptación:**
  - [ ] Las ediciones se guardan en BD y se mantienen al reabrir.

### RF-32 · Editar resumen final
- **Evidencia:** Test · **Tarjeta:** 5.4
- **Criterios de aceptación:**
  - [ ] Las ediciones del resumen final se guardan y se usan en la exportación.

### RF-33 · Exportar informe
- **Descripción:** se exporta un informe con metadatos, resumen y transcripción (y, opcionalmente, sugerencias) a PDF, DOCX y TXT.
- **Evidencia:** Test · **Tarjeta:** 5.4
- **Criterios de aceptación:**
  - [ ] Los tres ficheros se generan y se abren sin error con su biblioteca de lectura.
  - [ ] El contenido exportado coincide con el de la BD (incluidas las ediciones).

### Configuración

### RF-34 · Idiomas
- **Evidencia:** Test · **Tarjeta:** 5.2
- **Criterios de aceptación:**
  - [ ] Se puede elegir el idioma de la interfaz y el de transcripción por separado, y se aplican en la siguiente sesión.

### RF-35 · Micrófono
- **Evidencia:** Test · **Tarjeta:** 5.2
- **Criterios de aceptación:**
  - [ ] El micrófono elegido se guarda y se usa por defecto en las siguientes sesiones.

### RF-36 · Modelos de ASR y LLM
- **Evidencia:** Test · **Tarjeta:** 5.2
- **Criterios de aceptación:**
  - [ ] Se puede elegir entre los adaptadores y modelos disponibles, y la elección se aplica sin tocar el código.

### RF-37 · Estilo de preguntas y criterio de bloque
- **Evidencia:** Test · **Tarjeta:** 5.2
- **Criterios de aceptación:**
  - [ ] El estilo elegido (p. ej. formal/cercano, abiertas/cerradas) se incluye en el prompt de generación.
  - [ ] El criterio y el parámetro de cierre de bloque se pueden cambiar desde la configuración.

### Evaluación

### RF-38 · WER, DER y latencia sobre el dataset
- **Descripción:** el comando `evaluar` (y después la vista de Evaluación) ejecuta el sistema sobre los fragmentos del dataset y calcula WER, DER y latencia extremo a extremo.
- **Evidencia:** Test + Experimento · **Tarjetas:** 1.3, 6.1
- **Criterios de aceptación:**
  - [x] Las métricas coinciden con valores calculados a mano en un caso de prueba pequeño.
  - [x] Cada ejecución guarda un informe con fecha, hardware, configuración y resultados en `docs/tfg/experimentos/`.
- **Nota de estado:** criterios verificados el 2026-12-14 con casos calculados a mano y un fragmento sintético. Falta la primera ejecución sobre el dataset real (tarjeta 1.1, tras corregir las referencias) y la vista gráfica (6.1).


### RF-39 · Métricas de resumen, alucinación, coste y cobertura
- **Evidencia:** Experimento · **Tarjeta:** 6.1
- **Criterios de aceptación:**
  - [ ] Se calculan al menos una métrica de resumen (ROUGE, BERTScore o LLM-as-a-judge), la tasa de alucinación, el uso de recursos y coste, y la cobertura de temas, para los 10 fragmentos.

### RF-40 · Vista de Evaluación
- **Evidencia:** Test + Revisión manual · **Tarjeta:** 6.1
- **Criterios de aceptación:**
  - [ ] Desde la vista se eligen fragmentos y configuración, se lanza la evaluación y se ven métricas por fragmento y agregadas.

### Privacidad y seguridad

### RF-41 · Consentimiento obligatorio
- **Evidencia:** Test · **Tarjeta:** 5.5
- **Criterios de aceptación:**
  - [ ] No se puede iniciar una sesión sin un consentimiento registrado (fecha, texto aceptado y alcance: transcripción y, opcionalmente, audio).

### RF-42 · Contraseña de acceso
- **Evidencia:** Test · **Tarjeta:** 5.5
- **Criterios de aceptación:**
  - [ ] Sin la contraseña correcta no se puede acceder a entrevistas, transcripciones ni grabaciones.

### RF-43 · Borrado completo
- **Evidencia:** Test · **Tarjeta:** 5.5
- **Criterios de aceptación:**
  - [ ] Borrar una entrevista elimina sus segmentos, resúmenes, sugerencias, documentos, vectores y audio, sin dejar restos en BD ni en disco.
- **Nota de estado:** el borrado en cascada de la BD y el de los vectores están probados (`test_borrar_entrevista_borra_todo_en_cascada`, `test_almacen_sqlite_vec_cumple_el_puerto`). Falta el borrado del audio en disco y la acción en la interfaz (5.5).

---

## Requisitos no funcionales


### RNF-01 · Procesamiento local por defecto
- **Evidencia:** Test · **Tarjetas:** 1.4, 6.1
- **Criterios de aceptación:**
  - [ ] Con la red desactivada (y los modelos ya descargados), una sesión completa funciona de principio a fin.
  - [ ] La configuración por defecto no tiene ningún proveedor remoto activo.

### RNF-02 · Proveedores intercambiables
- **Evidencia:** Test · **Tarjetas:** 1.4, 3.2
- **Criterios de aceptación:**
  - [ ] ASR, diarización, LLM, embeddings y base vectorial se usan solo a través de sus interfaces; cambiar de implementación solo requiere tocar la configuración (test con implementaciones simuladas).
- **Nota de estado:** puertos y fakes definidos y probados (`test_fakes_cumplen_los_puertos`, `test_almacen_sqlite_vec_cumple_el_puerto`); el banco elige motores por nombre. Falta la selección por fichero de configuración de la aplicación (tarjeta 3.2).


### RNF-03 · Conector en la nube de ejemplo
- **Evidencia:** Test + Revisión manual · **Tarjeta:** 3.2
- **Criterios de aceptación:**
  - [ ] Existe un adaptador remoto desactivado por defecto.
  - [ ] Activarlo muestra un aviso explícito de que los datos saldrán del equipo.

### RNF-04 · Latencia
- **Descripción:** el enunciado fija una latencia orientativa por debajo de 2-3 s.
- **Evidencia:** Experimento · **Tarjetas:** 1.1, 2.1, 2.4
- **Criterios de aceptación:**
  - [ ] La latencia media desde la emisión del audio hasta el texto confirmado en pantalla es ≤ 3 s en los fragmentos del dataset, en el equipo de referencia.
  - [x] Se informa también del percentil 90.
- **Nota de estado (2026-12-17):** con el motor elegido (ADR-006), en tiempo real y junto a la diarización, la media por palabra es de 2,56 s y el p90 de 3,74 s en E02, E05 y E07; el peor fragmento es E05, con 2,81 s (`experimentos/2026-12-17_asr_y_diarizacion_streaming.md`, sección 4.2). Falta:
  - medir con los 10 fragmentos (6.1);
  - medir hasta la pantalla (2.4): hoy se mide hasta la salida del motor.

### RNF-05 · El LLM no bloquea el ASR
- **Evidencia:** Test · **Tarjetas:** 1.4, 2.3
- **Criterios de aceptación:**
  - [x] Con un LLM simulado que tarda 10 s por llamada, la latencia del ASR no aumenta más de un 10 % respecto a la ejecución sin LLM.
- **Nota de estado:** verificado el 2026-12-14 con el criterio literal (`test_llm_lento_no_bloquea_la_transcripcion`: audio a velocidad real, LLM de 10 s por llamada, latencia del ASR ≤ 110 % de la ejecución sin LLM). Se volverá a medir con el LLM real en 2.3.


### RNF-06 · Ventana de contexto acotada
- **Evidencia:** Test + Experimento · **Tarjeta:** 4.1
- **Criterios de aceptación:**
  - [ ] Ninguna llamada al LLM supera el presupuesto de tokens configurado, ni siquiera en la entrevista más larga del dataset (comprobado en el log).
  - [ ] El tamaño de entrada no crece con la duración de la entrevista.

### RNF-07 · Calidad de transcripción
- **Evidencia:** Experimento · **Tarjetas:** 1.1, 6.1
- **Criterios de aceptación:**
  - [ ] El WER global del ASR en streaming, en tiempo real sobre las referencias revisadas del dataset, es ≤ **20 %** (umbral fijado en ADR-006).
- **Nota de estado (2026-12-17):** 16,3 % en E02, E05 y E07 (en tiempo real, con la diarización en marcha). Falta medirlo con los 10 fragmentos (6.1).

### RNF-08 · Calidad de diarización
- **Evidencia:** Experimento · **Tarjetas:** 1.2, 6.1
- **Criterios de aceptación:**
  - [ ] El DER medio de la diarización en directo sobre el dataset es ≤ **20 %** (collar de 0,25 s, solapes incluidos; umbral fijado en ADR-007).
  - [ ] El acierto de rol (entrevistador/entrevistado) en directo es ≥ **80 %** de la voz.
- **Nota de estado (2026-12-17):** DER del 16,6 % y acierto de rol del 86,4 % en E02, E05 y E07, en tiempo real. Falta medirlo con los 10 fragmentos (6.1).

### RNF-09 · Alucinaciones
- **Evidencia:** Experimento · **Tarjetas:** 4.3, 6.1
- **Criterios de aceptación:**
  - [ ] La tasa de afirmaciones no respaldadas en los resúmenes se mide en los 10 fragmentos y no supera el umbral fijado (**umbral por fijar tras el ADR de la tarjeta 4.3**).

### RNF-10 · Multiidioma
- **Evidencia:** Test · **Tarjetas:** 1.5, 5.2
- **Criterios de aceptación:**
  - [ ] Todos los textos de la interfaz salen de ficheros de traducción; añadir un idioma no requiere tocar el código.

### RNF-11 · Legibilidad de la vista en directo
- **Evidencia:** Revisión manual · **Tarjetas:** 1.5, 5.1
- **Criterios de aceptación:**
  - [ ] Las preguntas sugeridas usan una tipografía de al menos 28 px a la resolución de referencia y contrastan claramente con el fondo.
  - [ ] En una prueba con al menos una persona, esta lee la pregunta principal en menos de 3 s sin buscarla (observación documentada).

### RNF-12 · Datos sensibles fuera del repositorio
- **Evidencia:** Revisión manual + Test · **Tarjeta:** 1.6
- **Criterios de aceptación:**
  - [ ] `.gitignore` excluye audio, dataset, BD, modelos y secretos.
  - [x] Ningún token ni contraseña aparece en el código; se leen de variables de entorno o de un fichero ignorado.
- **Nota de estado:** verificado el 2026-12-14 (`tests/test_repositorio.py`). Además, los informes de evaluación guardan el texto transcrito fuera del repositorio.


### RNF-13 · Contraseñas seguras
- **Evidencia:** Test · **Tarjeta:** 5.5
- **Criterios de aceptación:**
  - [ ] La contraseña se guarda con un hash con sal (argon2 o bcrypt), nunca en claro.

### RNF-14 · Reproducibilidad
- **Evidencia:** Test · **Tarjeta:** 1.6
- **Criterios de aceptación:**
  - [x] En un equipo limpio, clonar e instalar con un comando deja el entorno listo, y `pytest` pasa.
- **Nota de estado:** verificado el 2026-12-14 en el equipo de referencia: `scripts\windows\tareas.ps1 -Accion todo` construye la imagen desde cero (Docker Desktop, GPU visible) y `pytest` pasa 36/36 dentro del contenedor (registro en `D:\TFG\datos\logs\todo.txt`).


### RNF-15 · Decisiones justificadas
- **Descripción:** el cliente exige justificar todas las decisiones tecnológicas.
- **Evidencia:** Documento · **Tarjetas:** 1.1, 1.2, 1.4, 1.5, 3.2
- **Criterios de aceptación:**
  - [ ] Hay un ADR en `DECISIONES.md` para lenguaje, ASR, diarización, LLM, embeddings, BD relacional, base vectorial, tecnología de interfaz, criterio de bloque y método de alucinaciones, cada uno con al menos 2 alternativas comparadas.
- **Nota de estado (2026-12-17):** hay ADR de lenguaje (002), BD relacional (003), base vectorial (004), interfaz (005), ASR (006, 6 alternativas medidas) y diarización (007, 3 medidas y 2 descartadas con motivo), además del entorno (001). Faltan LLM, *embeddings*, criterio de bloque y método de alucinaciones.


### RNF-16 · Plataforma y equipo de referencia
- **Evidencia:** Experimento · **Tarjetas:** 0.3, 6.1
- **Criterios de aceptación:**
  - [x] El hardware del equipo de referencia (portátil del autor, Windows) está documentado en los experimentos.
  - [ ] El sistema completo funciona en ese equipo.
- **Nota de estado (`Parcial`):** hardware documentado (Ryzen 5 5600X, RTX 2060 12 GB, 16 GB RAM) y PoC de ASR + diarización ejecutada en él mediante Docker con GPU (ADR-001; experimento 2026-12-12). Falta el segundo criterio: el sistema completo (tarjeta 6.1).

### RNF-17 · Recursos
- **Evidencia:** Experimento · **Tarjeta:** 6.1
- **Criterios de aceptación:**
  - [ ] Durante una sesión de 20 minutos con el fichero más largo del dataset no se agota la RAM ni la VRAM, y se registran los picos de uso.

### RNF-18 · Evaluación cualitativa
- **Evidencia:** Documento · **Tarjeta:** 6.2
- **Criterios de aceptación:**
  - [ ] Existe una rúbrica documentada (fidelidad, relevancia, utilidad) aplicada por al menos 2 evaluadores, con medias y acuerdo entre evaluadores calculados.

### RNF-19 · Dataset
- **Evidencia:** Documento · **Tarjetas:** 0.5, 1.7, 2.5
- **Criterios de aceptación:**
  - [x] 10 fragmentos de 10-20 minutos que cubren los 3 escenarios, catalogados en `dataset/CATALOGO.md` con su licencia.
  - [ ] Cada fragmento tiene transcripción de referencia corregida a mano (texto + RTTM) y material previo.
- **Nota de estado (`Parcial`):** 10 fragmentos catalogados (P = 3, I = 3, T = 4) con licencia CC BY o uso autorizado por el tutor (14/12/2026). Faltan las referencias corregidas (1.7) y el material previo (2.5).

---

## Restricciones

- **Lenguaje:** se recomienda Python por su ecosistema de audio e IA, pero la elección debe justificarse (ADR).
- **Modelos locales:** ASR (Whisper, faster-whisper, Vosk…), diarización (pyannote, NeMo o la del propio ASR) y LLM local (Ollama con Llama, Qwen, Mistral…). Hay que comparar al menos 2-3 opciones de ASR y de diarización.
- **Base de datos:** local, a elegir; la arquitectura se muestra en esquemas.
- **Privacidad:** consentimiento para grabar y transcribir; cumplimiento del RGPD; seguridad básica de acceso. Discusión en la memoria de local frente a nube.
- **Dataset y evaluación:** 10 fragmentos de 10-20 min con material previo y referencias corregidas a mano; evaluación cuantitativa (WER, DER, latencia, coste, métricas de resumen) y cualitativa (rúbrica humana).
- **Equipo de referencia:** equipo del autor con Windows 11, AMD Ryzen 5 5600X, NVIDIA RTX 2060 (12 GB) y 16 GB de RAM; ejecución en Docker con GPU (ADR-001, experimento 2026-12-12).
- **Normas del proyecto (`CLAUDE.md`):** Claude no interactúa con GitHub; las operaciones remotas las hace el autor.
