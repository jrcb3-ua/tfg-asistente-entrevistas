# 4. Metodología y planificación

> Borrador · Sprint 0 · 2026-12-12

## 4.1 Enfoque de desarrollo

El proyecto sigue un enfoque **iterativo e incremental inspirado en Scrum**, adaptado a una sola persona. El trabajo se divide en siete *sprints* de unas dos semanas. Cada uno cierra un incremento verificable del sistema o de la investigación que lo sostiene.

| Sprint | Contenido | Resultado esperado |
|---|---|---|
| S0 · Fundamentos e investigación | Estado del arte, análisis de herramientas, prueba de concepto, requisitos, inicio del dataset | Problema acotado, requisitos verificables, viabilidad comprobada |
| S1 · Comparativa tecnológica y arquitectura | Comparativas de ASR, diarización e interfaz; arquitectura; repositorio; banco de evaluación | Stack justificado con datos y base de código |
| S2 · Pipeline de audio en directo | Captura, ASR, diarización, fusión, orquestador, interfaz mínima | Transcripción con hablantes en pantalla, con latencia medida |
| S3 · Preparación y contexto | Gestión de entrevistas, LLM local, ingesta de documentos y RAG | Entrevista preparada con su contexto indexado |
| S4 · Inteligencia en directo | Bloques, resumen progresivo, cadena de prompts, alucinaciones | Sugerencias trazables durante la entrevista |
| S5 · Interfaz completa y cierre funcional | Vistas finales, resumen final, exportación, privacidad | Producto completo |
| S6 · Evaluación y memoria final | Evaluación cuantitativa y cualitativa, memoria y defensa | Resultados y entrega |

La memoria se redacta **en cada sprint** (una tarjeta «Memoria SX» por sprint), no al final, para que refleje las decisiones y problemas cuando todavía están recientes.

## 4.2 Herramientas de gestión

- **Tablero Trello.** Cada sprint es una lista con sus tarjetas, y las tarjetas pasan por «En proceso», «Verificación» y «Terminado». Cada tarjeta contiene:
  - historia de usuario;
  - descripción;
  - criterios de aceptación;
  - dependencias;
  - requisitos de `SPECS.md` que cubre;
  - una checklist de tareas.

  Las etiquetas distinguen el tipo de trabajo (Investigación, Dataset, Evaluación, Desarrollo, Memoria). La etiqueta «Ruta crítica» marca las tareas que retrasan todo el proyecto si se retrasan.
- **Repositorio Git local.** Las operaciones con el repositorio remoto las hace el autor.

## 4.3 Documentación viva y trazabilidad

Para que la memoria se pueda construir sobre evidencias, el proyecto mantiene una **documentación viva** en `docs/tfg/`, que se actualiza durante el desarrollo:

| Documento | Contenido |
|---|---|
| `SPECS.md` | Requisitos con ID estable, criterios de aceptación, tipo de evidencia y tarjeta asociada |
| `DECISIONES.md` | Registro de decisiones (ADR): alternativas, criterios, comparativa y motivo |
| `STACK.md` | Tecnologías y dependencias, con la funcionalidad que las motivó y su ADR |
| `FEATURES_LOG.md` | Una entrada por funcionalidad: qué se hizo, problemas y soluciones, verificación |
| `experimentos/` | Resultados de mediciones con hardware, versiones y comando para reproducirlas |
| `BIBLIOGRAFIA.md` | Referencias comprobadas, con su aportación al TFG |

La cadena de trazabilidad es: **objetivo → requisito (SPECS) → tarjeta (Trello) → código y tests → verificación → memoria**. Cada requisito declara cómo se verificará (test automático, experimento, revisión manual o documento). Antes de cerrar una tarjeta se comprueba, criterio por criterio, que hay evidencia de su cumplimiento.

## 4.4 Asistencia de IA en el desarrollo

El desarrollo se apoya en un asistente de IA (Claude) para tareas de investigación, redacción técnica y programación. Lo hace bajo procedimientos definidos como *skills*: especificación de requisitos, registro de decisiones, desarrollo de funcionalidades, verificación y redacción de la memoria. Estos procedimientos obligan a documentar en el momento y a verificar con evidencia.

Las decisiones finales, la revisión de resultados y la responsabilidad del trabajo son del autor. Por norma del proyecto, el asistente no interactúa con servicios externos de control de versiones.

[PENDIENTE: confirmar con el tutor la forma de declarar el uso de herramientas de IA según la normativa de la escuela.]

## 4.5 Planificación temporal

[PENDIENTE: fechas de inicio y fin de cada sprint cuando se conozca la fecha de entrega. Al cierre del proyecto se comparará la planificación prevista con la real.]
