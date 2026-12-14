# 1. Introducción

> Borrador · Sprint 0 · 2026-12-12

## 1.1 Motivación

La entrevista es una de las herramientas de trabajo más extendidas en ámbitos muy distintos: el periodismo, la selección de personal o la investigación cualitativa en ciencias sociales. En todos ellos el entrevistador hace varias cosas a la vez. Escucha con atención y toma notas. Sigue mentalmente un guion de temas. Recuerda lo que sabe de antemano sobre la persona entrevistada (su biografía, su currículum o sus respuestas anteriores). Y decide en cada momento qué preguntar a continuación. Esa carga cognitiva hace que se pierdan oportunidades: un dato que merecía una repregunta, una contradicción que pasa desapercibida, un tema del guion que se queda sin tratar.

Los avances recientes en reconocimiento automático del habla (*Automatic Speech Recognition*, ASR) y en modelos de lenguaje de gran tamaño (*Large Language Models*, LLM) permiten hoy transcribir una conversación casi en tiempo real, distinguir a sus interlocutores y resumir lo dicho. Ya existen herramientas comerciales que lo hacen en reuniones en línea (capítulo 3). Sin embargo, tienen dos limitaciones importantes para el caso de la entrevista:

- **Procesan los datos en la nube.** Esto es delicado cuando la conversación contiene datos personales, a veces sensibles, sujetos al Reglamento General de Protección de Datos (RGPD).
- **No ayudan de forma proactiva a conducir la conversación** a partir del material preparado por el entrevistador.

Este Trabajo Fin de Grado (TFG) propone un asistente que acompaña al entrevistador durante la entrevista, funciona **íntegramente en local** y le sugiere preguntas de seguimiento **justificadas** por lo que se ha dicho y por la documentación previa.

## 1.2 Objetivo principal

Diseñar y desarrollar una herramienta que acompañe al entrevistador en tiempo real: que capture y transcriba el audio identificando a cada interlocutor, resuma progresivamente la conversación y sugiera preguntas de seguimiento apoyándose en la documentación previa (guion, biografía, currículum, notas).

## 1.3 Objetivos secundarios

| ID | Objetivo | Requisitos relacionados (`SPECS.md`) |
|---|---|---|
| OS-1 | Crear un pequeño dataset de entrevistas (audio, transcripción de referencia y material previo) para probar y evaluar el sistema. | RNF-19 |
| OS-2 | Investigar y evaluar técnicas de ASR en streaming y de diarización para diferenciar entrevistador y entrevistado en tiempo real. | RF-11, RF-12, RNF-04, RNF-07, RNF-08 |
| OS-3 | Diseñar e implementar un módulo de resumen progresivo de los bloques conversacionales basado en LLM. | RF-15 – RF-18, RF-25, RNF-06 |
| OS-4 | Plantear un esquema de integración del contexto previo (biografía, guion) que enriquezca los prompts. | RF-05 – RF-08 |
| OS-5 | Desarrollar un motor de generación dinámica de preguntas mediante encadenamiento de prompts (*prompt chaining*) que combine resumen y contexto. | RF-19 – RF-23 |
| OS-6 | Evaluar el sistema de forma cuantitativa y cualitativa. | RF-38 – RF-40, RNF-09, RNF-18 |

A estos objetivos se suman dos exigencias transversales del enunciado:
- **Privacidad por diseño:** procesamiento local, consentimiento y seguridad de acceso (RNF-01, RF-41 – RF-43).
- **Justificación de todas las decisiones tecnológicas** (RNF-15).

## 1.4 Alcance

El sistema es una aplicación para el portátil del entrevistador, con interfaz en castellano preparada para otros idiomas. Toma el audio del micrófono (o de un fichero, para evaluar). Distingue al menos entre entrevistador y entrevistado. Usa modelos locales de ASR, diarización y LLM, y deja un conector a la nube de ejemplo, desacoplado y desactivado.

Quedan fuera del alcance: unirse a videollamadas como participante automático, la traducción simultánea, el uso multiusuario o en servidor, y la implementación real de un proveedor en la nube. El detalle está en `docs/tfg/SPECS.md`.

## 1.5 Estructura del documento

[PENDIENTE: completar cuando la estructura de capítulos esté cerrada. Estructura prevista en `tfg-memoria/references/estructura.md`: estado del arte (cap. 2), herramientas existentes (cap. 3), metodología (cap. 4), requisitos (cap. 5), comparativas y stack (cap. 6), arquitectura (cap. 7), implementación (cap. 8), dataset (cap. 9), evaluación (cap. 10), discusión (cap. 11) y conclusiones (cap. 12).]
