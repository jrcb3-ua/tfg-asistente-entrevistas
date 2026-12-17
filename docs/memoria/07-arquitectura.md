# 7. Arquitectura y diseño

> Borrador · Sprint 1 (tarjetas 1.4, 1.5 y 1.8) · Fuentes: `docs/tfg/ARQUITECTURA.md`, `docs/tfg/MODELO_DATOS.md`, ADR-001 a ADR-005

## 7.1. Visión general

El sistema sigue las tres fases del esquema del cliente: preparación antes de la entrevista (documentos, RAG y temas), procesamiento en directo (transcripción, diarización, fusión, bloques y encadenamiento de prompts) y revisión posterior. La Figura 7.1 muestra los componentes y sus relaciones.

[PENDIENTE: Figura 7.1 · diagrama de componentes exportado desde `docs/tfg/ARQUITECTURA.md` §1]

Se distinguen tres partes:

- **Interfaz** en el navegador del propio equipo, con las seis vistas del enunciado. El navegador captura además el micrófono (ADR-005).
- **Backend** en Python 3.12 (ADR-002), dentro de un contenedor Docker con acceso a la GPU (ADR-001). Contiene el orquestador de la sesión en directo, la ingesta de documentos, la cadena de prompts y el banco de evaluación.
- **Datos locales** en un único fichero SQLite con los datos relacionales y los vectores (ADR-003 y ADR-004), fuera del repositorio de código.

El LLM se sirve en local con Ollama en un segundo contenedor [PENDIENTE: confirmar en el ADR de la tarjeta 3.2].

## 7.2. Núcleo, puertos y adaptadores

Para que cambiar de proveedor no obligue a tocar el resto del sistema (RNF-02), el núcleo no depende de ningún proveedor concreto. Se aplica el patrón de puertos y adaptadores [PENDIENTE: cita de Cockburn sobre la arquitectura hexagonal, por fichar en BIBLIOGRAFIA.md]: cada dependencia externa se usa solo a través de una interfaz (puerto) con un contrato explícito, y cada proveedor se conecta mediante un adaptador seleccionable en la configuración.

| Puerto | Contrato | Adaptadores previstos |
|---|---|---|
| `FuenteAudio` | Bloques de 16 kHz mono, consecutivos y sin huecos; en tiempo real, cada bloque se entrega cuando ha sonado | Archivo (RF-10), micrófono nativo, navegador por WebSocket |
| `MotorASR` | Eventos de texto parciales (sustituibles) y confirmados (definitivos) | Los candidatos de la comparativa de la tarjeta 1.1 |
| `Diarizador` | Turnos de hablante en línea; registro opcional de la huella de voz del entrevistador | Los candidatos de la tarjeta 1.2 |
| `ProveedorLLM` | Generación con presupuesto de tokens explícito; informa de tokens, tiempo y coste; declara si es local | Ollama; conector en la nube de ejemplo desactivado (RNF-03) |
| `ProveedorEmbeddings` | Vectores normalizados de dimensión fija | Modelo multilingüe local (tarjeta 3.3) |
| `AlmacenVectorial` | k vecinos por coseno filtrados por entrevista y borrado completo de una entrevista | sqlite-vec (ADR-004) |

Cada puerto tiene una implementación simulada (*fake*) con la que se prueban el orquestador y el banco de evaluación sin modelos. Entre ellas destacan los «oráculos» de ASR y diarización, que reproducen una transcripción de referencia al ritmo del audio.

## 7.3. Orquestador de la sesión en directo

El requisito más delicado de la arquitectura es que el LLM, mucho más lento que el resto, nunca retrase la transcripción (RNF-05). El orquestador, basado en `asyncio`, lo garantiza con tres mecanismos (Figura 7.2):

1. El audio se reparte mediante colas sin límite entre la fuente y el ASR y la diarización, de modo que no se pierde.
2. El ASR y la diarización se ejecutan en hilos, para que su cálculo no congele el bucle de eventos.
3. Los bloques cerrados se envían al LLM con una inserción no bloqueante en una cola acotada. Si la cola está llena, se descarta el trabajo más antiguo, porque en directo importa más la actualidad que completar un resumen atrasado, y se avisa a la interfaz.

[PENDIENTE: Figura 7.2 · diagrama de secuencia exportado desde `docs/tfg/ARQUITECTURA.md` §4]

Este diseño se ha verificado con un test automático. Con un LLM simulado cuatro veces más lento que el ritmo de cierre de bloques, el retraso del texto confirmado no aumenta respecto a un LLM instantáneo (menos de 0,15 s de diferencia), y la transcripción resultante es idéntica (`tests/test_arquitectura.py`).

## 7.4. Modelo de datos

El esquema relacional (Figura 7.3) se organiza en torno a la entidad `entrevista`, de la que dependen participantes, documentos y sus fragmentos, temas, segmentos, bloques, sugerencias, log y consentimientos.

[PENDIENTE: Figura 7.3 · diagrama entidad-relación de `docs/tfg/MODELO_DATOS.md`]

Decisiones principales:

- **Estado exacto frente a búsqueda semántica.** Lo que debe ser exacto (temas cubiertos, preguntas hechas, estado de cada sugerencia) se guarda en tablas relacionales. El RAG solo se usa para recuperar contexto por similitud.
- **Trazabilidad.** Cada sugerencia guarda los identificadores de los segmentos y fragmentos que la justifican, y el log conserva cada llamada al LLM con sus tokens y su tiempo.
- **Derecho de supresión (RF-43).** Todas las tablas dependientes se borran en cascada con la entrevista. Como los vectores están en el mismo fichero (ADR-004), el borrado completo es una única transacción.

## 7.5. Canal en tiempo real

El backend y la interfaz se comunican por WebSocket con mensajes JSON versionados de seis tipos: segmento, sugerencia, tema, resumen, estado y acción sobre una sugerencia. El audio viaja en sentido contrario como PCM de 16 bits en bloques de 100 ms. En el entorno de pruebas, el canal medido añade 0,10 ms de mediana y 0,63 ms en el percentil 95 (`experimentos/2026-12-14_almacen_vectorial_y_canal.md`), menos del 0,1 % del presupuesto de latencia de 3 s (RNF-04). [PENDIENTE: medida de extremo a extremo con el navegador real en Windows, tarjeta 2.4]

## 7.6. Privacidad: procesamiento local frente a la nube

[PENDIENTE: desarrollar en el capítulo 11 a partir de `docs/tfg/ARQUITECTURA.md` §7. Ideas principales: con la configuración por defecto ningún dato sale del equipo; usar un servicio en la nube convertiría al proveedor en encargado del tratamiento (art. 28 RGPD), con contrato, información a los interesados y garantías para las transferencias internacionales; por eso solo se implementa la versión local y el conector en la nube queda desactivado y con aviso.]
