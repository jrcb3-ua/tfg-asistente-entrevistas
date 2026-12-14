# tfg-asistente-entrevistas

**Asistente inteligente para entrevistas en tiempo real** · Trabajo Fin de Grado

Aplicación local que acompaña al entrevistador durante la entrevista:
- transcribe el audio e identifica quién habla;
- resume la conversación por bloques;
- sugiere preguntas de seguimiento justificadas por lo dicho y por la documentación previa (guion, biografía, CV).

Todo funciona en el propio portátil, sin enviar datos a la nube.

> Estado: **Sprint 0 completado** (investigación, requisitos y prueba de concepto). El código del producto empieza en el Sprint 1. Resumen en [`docs/tfg/RESUMEN_S0.md`](docs/tfg/RESUMEN_S0.md).

## Mapa del repositorio

| Ruta | Contenido |
|---|---|
| `docs/tfg/RESUMEN_S0.md` | **Empieza aquí:** qué se hizo en el Sprint 0, resultados y pendientes |
| `docs/tfg/SPECS.md` | Requisitos (62, con ID, criterios de aceptación y tarjeta de Trello) |
| `docs/tfg/BIBLIOGRAFIA.md` | 33 referencias comprobadas, por tema |
| `docs/tfg/ANALISIS_HERRAMIENTAS.md` | Comparativa de Otter, Fireflies, Notta, tl;dv, Copilot y Gemini |
| `docs/tfg/experimentos/` | Resultados medidos (prueba de concepto 0.3) |
| `docs/tfg/DECISIONES.md` · `STACK.md` · `FEATURES_LOG.md` | Documentación viva: decisiones, tecnologías y funcionalidades |
| `docs/memoria/` | Borradores de la memoria (capítulos 1-4) |
| `dataset/CATALOGO.md` · `FUENTES.md` | Catálogo del dataset y fuentes para completarlo |
| `poc/` | Scripts de la prueba de concepto (desechables) |

Los audios, el dataset y cualquier dato personal **no se guardan en este repositorio** (ver `.gitignore`). Están en `D:\TFG\datos\`.

## Gestión del proyecto
- Tablero Trello «TFG - Jose Ramon»: sprints S0-S6, con requisitos y dependencias en cada tarjeta.
- Normas del proyecto: `D:\TFG\CLAUDE.md`.
