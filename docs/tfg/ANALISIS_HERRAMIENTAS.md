# Análisis de herramientas existentes

> Última actualización: 2026-12-12 · Tarjeta 0.2
> Información consultada en diciembre de 2026 en las webs oficiales y en análisis publicados (fuentes al final). Los precios y funciones cambian a menudo: se indican como referencia del momento de la consulta.

## 1. Qué se analiza y por qué

El TFG propone un asistente que, **durante** una entrevista presencial y **en local**, transcribe, identifica quién habla, resume por bloques y **sugiere preguntas justificadas a partir de la conversación y de la documentación previa** (guion, biografía, CV). Para situar la propuesta se analizan las seis herramientas que cita el enunciado, todas ellas asistentes de reuniones con IA.

## 2. Criterios (los mismos para todas)

| Criterio | Qué se mira |
|---|---|
| C1 · Transcripción en directo | ¿Se ve el texto mientras se habla? |
| C2 · Identificación de hablantes | ¿Distingue quién habla? |
| C3 · Resumen | ¿Genera resumen? ¿Durante o solo al final? |
| C4 · Ayuda en directo | ¿Sugiere preguntas o responde dudas durante la conversación? |
| C5 · Contexto previo | ¿Puede usar documentos preparados de antemano (guion, CV, biografía)? |
| C6 · Trazabilidad | ¿Justifica sus sugerencias con lo dicho o con el contexto? |
| C7 · Dónde se procesan los datos | Nube (y región) o local |
| C8 · Privacidad declarada | Certificaciones y compromisos públicos (RGPD, SOC 2, entrenamiento) |
| C9 · Escenario de uso | Reunión en línea (bot que se une) o también entrevista presencial |
| C10 · Precio orientativo | Plan gratuito y plan de pago más barato |

## 3. Tabla comparativa

Leyenda: ✅ sí · ⚠️ parcial o con condiciones · ❌ no · — no consta en la documentación consultada.

| | Otter.ai | Fireflies.ai | Notta | tl;dv | Copilot en Teams | Gemini en Meet |
|---|---|---|---|---|---|---|
| **C1 Transcripción en directo** | ✅ | ✅ | ✅ | ⚠️ graba y transcribe; orientado a notas tras la reunión | ✅ (requiere activar transcripción) | ⚠️ toma notas en segundo plano |
| **C2 Hablantes** | ✅ etiqueta con nombres de los participantes; mejora con muestras previas de voz | ✅ nombres en Meet y Zoom; «Speaker 1/2» en otras plataformas | ✅ | ✅ | ✅ | ✅ |
| **C3 Resumen** | ✅ durante y al final | ✅ al final; resúmenes limitados por créditos de IA en planes bajos | ✅ (de pago) | ✅ al final, también multirreunión | ✅ «recap» durante y al final | ✅ «resumen hasta ahora» durante; documento al final |
| **C4 Ayuda en directo** | ⚠️ chat para preguntar sobre la reunión (bajo demanda) | ⚠️ *Live Assist*: sugerencias y respuestas durante la llamada | ❌ | ❌ | ⚠️ bajo demanda: «sugerir preguntas de seguimiento», «¿qué queda sin resolver?» | ❌ |
| **C5 Contexto previo** | ❌ | ⚠️ base de conocimiento de reuniones anteriores | ⚠️ consulta sobre el historial de reuniones | ⚠️ informes sobre varias reuniones | ⚠️ datos de Microsoft 365 de la organización | ⚠️ ecosistema de Google Workspace |
| **C6 Trazabilidad** | ⚠️ enlaza respuestas a la transcripción | ⚠️ | — | ⚠️ | ⚠️ | — |
| **C7 Procesamiento** | Nube (EE. UU.) | Nube; opción de no retener datos en el procesamiento de IA | Nube | Nube en la UE (Alemania) | Nube de Microsoft | Nube de Google |
| **C8 Privacidad declarada** | Indica que solo entrena su modelo de identificación de hablantes | SOC 2 Tipo II, RGPD, HIPAA | — | SOC 2 Tipo II, RGPD, AI Act; no entrena con datos de clientes | Políticas corporativas de Microsoft 365 | Políticas de Google Workspace |
| **C9 Escenario** | Reuniones en línea (bot) y grabación desde móvil | Reuniones en línea (bot o extensión de Chrome) | Reuniones en línea y subida de ficheros | Reuniones en línea (bot visible) | Solo Teams; no funciona en reuniones de otras organizaciones | Meet; desde agosto de 2026 también reuniones presenciales con el móvil |
| **C10 Precio** | Gratis 300 min/mes (30 min por reunión); Pro 8,33 $/mes anual | Gratis limitado; Pro 10 $/usuario/mes anual | Gratis 120 min/mes (3 min por conversación); Pro 8,17 $/mes anual | Gratis; Pro ≈ 18-20 $/usuario/mes | Licencia Microsoft 365 Copilot | Planes Workspace elegibles o Google AI Pro/Ultra |

## 4. Observaciones por herramienta

- **Otter.ai.** Es la referencia del sector en transcripción en directo. Permite preguntar a la IA sobre la reunión mientras ocurre, pero es el usuario quien tiene que preguntar: no propone preguntas por sí sola. Admite inglés, francés y castellano.
- **Fireflies.ai.** Es la más completa en ayuda en directo (*Live Assist*). Está muy orientada a equipos comerciales y a integrarse con CRM. Las funciones de IA consumen créditos.
- **Notta.** Se centra en transcribir (58 idiomas) y resumir. Su plan gratuito corta cada conversación a los 3 minutos, así que no sirve ni para probarla con una entrevista real.
- **tl;dv.** Es la más sólida en privacidad europea: aloja los datos en la UE y no entrena con ellos. Su fuerte es el análisis posterior (notas, clips, informes), no la ayuda durante la conversación.
- **Copilot en Teams.** Es la más cercana a nuestra idea de «sugerir preguntas»: tiene un prompt predefinido para sugerir preguntas de seguimiento. Pero funciona bajo demanda, solo dentro de Teams, solo con la licencia corporativa y sin un guion propio cargado.
- **Gemini en Meet.** Toma notas y genera un «resumen hasta ahora». Desde 2026 funciona también en reuniones presenciales desde el móvil. No sugiere preguntas, y la ayuda oficial solo garantiza algunos idiomas europeos.

## 5. Conclusiones: huecos que cubre el TFG

1. **Todas procesan los datos en la nube.** Ninguna permite trabajar 100 % en local. En entrevistas con datos personales o sensibles (RRHH, investigación con participantes, periodismo con fuentes) eso complica el consentimiento y el cumplimiento del RGPD. El TFG funciona **en local por defecto**, con la nube solo como conector opcional y desacoplado.
2. **Ninguna sugiere preguntas de forma proactiva a partir de un guion o de documentos preparados.** Lo más parecido (Copilot, Fireflies) responde cuando se le pide y se apoya en la transcripción o en reuniones anteriores, no en el CV o la biografía del entrevistado. El TFG genera 2-3 preguntas por bloque combinando lo dicho con el material previo (RAG).
3. **Ninguna gestiona la cobertura de un guion.** No marcan qué temas previstos se han tratado y cuáles quedan pendientes. Es una necesidad básica de la entrevista semiestructurada, y el TFG la resuelve con el panel lateral de temas.
4. **La trazabilidad es limitada.** Ninguna explica de forma sistemática por qué sugiere algo, ni guarda un registro de sugerencias mostradas, usadas o descartadas. En el TFG cada sugerencia lleva su justificación («mencionó X», «tema del guion pendiente») y siempre queda en el log.
5. **Están pensadas para reuniones en línea, con un bot que se une a la llamada.** El caso del TFG es otro: una entrevista, a menudo presencial, con el portátil del entrevistador y una pantalla tipo teleprompter que se lee de un vistazo.
6. **Lo que sí aportan como referencia:** la transcripción en directo con texto parcial, las etiquetas de hablante y el resumen «hasta ahora» son funciones maduras y esperadas por el usuario. El TFG debe igualarlas con modelos locales, y esa es la parte que más medición exige (latencia, WER, DER).

## Fuentes consultadas (diciembre de 2026)
- Otter.ai: análisis de precios y funciones de tl;dv (https://tldv.io/blog/otter-pricing/), Sonix (https://sonix.ai/resources/otter-ai-review-pricing/) y Fast Company (https://www.fastcompany.com/91633159/).
- Fireflies.ai: página oficial de precios (https://fireflies.ai/pricing) y del producto (https://fireflies.ai/notetaker); Sonix (https://sonix.ai/resources/fireflies-ai-pricing/).
- Notta: página oficial de precios (https://notta.ai/en/pricing); Sonix (https://sonix.ai/resources/notta-pricing/); Transkriptor (https://transkriptor.com/notta-review/).
- tl;dv: web oficial (https://tldv.io, https://tldv.io/about-us/); GetApp (https://www.getapp.com/all-software/a/tldv/).
- Copilot en Teams: soporte de Microsoft (https://support.microsoft.com/en-us/copilot-teams y https://support.microsoft.com/en-us/office/use-copilot-in-microsoft-teams-meetings-0bf9dd3c-96f7-44e2-8bb8-790bedf066b1).
- Gemini en Meet: ayuda de Google (https://support.google.com/meet/answer/14754931), blog de Google (https://blog.google/products-and-platforms/products/workspace/take-notes-for-me/) y Google Workspace Updates (https://workspaceupdates.googleblog.com/2026/08/take-notes-with-me-for-in-person-meetings-is-now-available.html).
