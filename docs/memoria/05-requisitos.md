# 5. Requisitos

> Borrador · Sprint 1 (tarjeta 1.8) · Fuente: `docs/tfg/SPECS.md` (actualizado el 2026-12-14)

Los requisitos se han obtenido del enunciado del cliente (`Materiales/AsistenteEntrevistasTiempoReal.pdf`) y de su esquema de funcionamiento, y se mantienen como documentación viva en `docs/tfg/SPECS.md`. Cada requisito tiene un identificador estable (RF-xx funcional, RNF-xx no funcional), una prioridad, unos criterios de aceptación comprobables, el tipo de evidencia con que se verificará (test, experimento, revisión manual o documento) y la tarjeta del tablero que lo implementa. Esta trazabilidad permite comprobar en cualquier momento qué está cumplido y con qué prueba (capítulo 10).

## 5.1. Alcance

El sistema es una aplicación local, que se ejecuta en el equipo del entrevistador y se usa desde su navegador, y que durante una entrevista:

1. captura el audio del micrófono;
2. lo transcribe en local en tiempo real e identifica quién habla;
3. agrupa la conversación en bloques y los resume de forma progresiva sin desbordar la ventana de contexto del LLM;
4. sugiere preguntas de seguimiento trazables, combinando lo dicho con la documentación previa (guion, biografía, CV, notas) recuperada mediante RAG;
5. lleva la cuenta de los temas del guion cubiertos y pendientes.

Al terminar, permite revisar, editar y exportar la transcripción y el resumen, e incluye un módulo de evaluación sobre un *dataset* propio de diez entrevistas.

Quedan **fuera del alcance**: un proveedor en la nube real (solo se deja un conector de ejemplo desactivado), las entrevistas con más de dos roles diferenciados, la traducción simultánea, el uso multiusuario o en servidor y la integración como *bot* en videollamadas.

## 5.2. Resumen

Se han definido 62 requisitos:

| Tipo | Prioridad alta | Prioridad media | Total |
|---|---|---|---|
| Funcionales (RF) | 34 | 9 | 43 |
| No funcionales (RNF) | 16 | 3 | 19 |
| **Total** | **50** | **12** | **62** |

Por tipo de evidencia: 38 se verifican con tests automáticos, 7 con tests y experimentos, 7 solo con experimentos, 6 combinan test y revisión manual, 3 con documentación y 1 con revisión manual.

## 5.3. Requisitos funcionales

Se agrupan según las vistas y fases del enunciado. La lista completa, con sus criterios de aceptación, está en el anexo [PENDIENTE: anexo generado desde SPECS.md].

| Grupo | Requisitos | Contenido |
|---|---|---|
| Gestión de entrevistas | RF-01 a RF-04 | Crear y listar entrevistas, participantes y huella de voz del entrevistador |
| Preparación | RF-05 a RF-08 | Documentos PDF, DOCX y TXT, troceado e indexado (RAG), temas y preguntas *a priori* |
| Captura, transcripción y diarización | RF-09 a RF-14 | Micrófono seleccionable, fichero como fuente simulada, texto parcial y confirmado, diarización en directo, segmentos y audio solo con consentimiento |
| Resumen progresivo | RF-15 a RF-18 | Bloques conversacionales con criterio configurable, resumen por bloque y global con entrada acotada |
| Sugerencias | RF-19 a RF-24 | 2-3 preguntas por bloque mediante encadenamiento de prompts, justificación trazable, filtrado de repetidas, estado de los temas, log y detección de afirmaciones no respaldadas |
| Vista en directo | RF-26 a RF-30 | Preguntas en grande y no ocultables; acciones fijar, usar y descartar; transcripción pequeña y ocultable; panel de guion |
| Revisión y exportación | RF-25, RF-31 a RF-33 | Resumen final, edición y exportación a PDF, DOCX y TXT |
| Configuración | RF-34 a RF-37 | Idioma, micrófono, modelos y estilo de preguntas |
| Evaluación | RF-38 a RF-40 | WER, DER y latencia; métricas de resumen, alucinación, coste y cobertura; vista de evaluación |
| Privacidad y seguridad | RF-41 a RF-43 | Consentimiento previo, contraseña y borrado completo |

## 5.4. Requisitos no funcionales

| ID | Requisito | Prioridad |
|---|---|---|
| RNF-01 | Todo el procesamiento es local por defecto | Alta |
| RNF-02 | Los proveedores (ASR, diarización, LLM, embeddings, base vectorial) son intercambiables por configuración | Alta |
| RNF-03 | Conector en la nube de ejemplo, desactivado por defecto y con aviso de privacidad | Media |
| RNF-04 | Latencia media del texto confirmado ≤ 3 s | Alta |
| RNF-05 | El LLM no bloquea la transcripción | Alta |
| RNF-06 | Presupuesto de tokens acotado por llamada al LLM | Alta |
| RNF-07 a RNF-09 | WER, DER y tasa de alucinación dentro de umbral [PENDIENTE: umbrales que fijarán los ADR de 1.1, 1.2 y 4.3] | Alta |
| RNF-10 | Interfaz en castellano preparada para varios idiomas | Media |
| RNF-11 | La vista en directo se lee de un vistazo | Alta |
| RNF-12 | Los datos sensibles y los secretos nunca entran en el repositorio | Alta |
| RNF-13 | Contraseñas guardadas con *hash* seguro | Alta |
| RNF-14 | Instalación reproducible y batería de tests ejecutable | Alta |
| RNF-15 | Toda decisión tecnológica está justificada con un ADR | Alta |
| RNF-16 | Funciona en Windows en el equipo de referencia | Alta |
| RNF-17 | Una entrevista de 20 minutos no agota la memoria del equipo de referencia | Media |
| RNF-18 | Evaluación cualitativa con rúbrica humana | Alta |
| RNF-19 | *Dataset* de 10 fragmentos catalogado y con licencia | Alta |

## 5.5. Restricciones

- **Lenguaje:** se recomienda Python, con justificación (ADR-002).
- **Modelos locales:** ASR, diarización y LLM locales, comparando al menos dos o tres opciones de ASR y de diarización.
- **Privacidad:** consentimiento para grabar y transcribir, cumplimiento del RGPD y seguridad básica de acceso.
- **Equipo de referencia:** Windows 11, AMD Ryzen 5 5600X, NVIDIA RTX 2060 (12 GB) y 16 GB de RAM. Por el bloqueo de bibliotecas que impone el Control inteligente de aplicaciones de Windows, el sistema se ejecuta en un contenedor Docker con acceso a la GPU (ADR-001).

## 5.6. Escenarios de uso y *dataset*

El enunciado define tres escenarios, que el *dataset* cubre (capítulo 9): entrevista de trabajo con CV (4 fragmentos), entrevista periodística a una persona con biografía conocida (3) y entrevista de investigación cualitativa con guion semiestructurado (3).
