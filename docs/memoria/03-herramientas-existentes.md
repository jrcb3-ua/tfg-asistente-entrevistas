# 3. Herramientas existentes

> Borrador · Sprint 0 · 2026-12-12 · Análisis completo y fuentes en `docs/tfg/ANALISIS_HERRAMIENTAS.md`

## 3.1 Selección y criterios

Para situar la propuesta se han analizado las seis herramientas que cita el enunciado: Otter.ai, Fireflies.ai, Notta y tl;dv, que son productos especializados, y Copilot en Microsoft Teams y Gemini en Google Meet, que son funciones de IA dentro de plataformas de reuniones. Todas se compararon con los mismos diez criterios: transcripción en directo (C1), identificación de hablantes (C2), resumen (C3), ayuda durante la conversación (C4), uso de contexto previo (C5), trazabilidad (C6), lugar de procesamiento (C7), privacidad declarada (C8), escenario de uso (C9) y precio (C10). La información se consultó en diciembre de 2026 en las webs oficiales y en análisis publicados. Precios y funciones cambian con frecuencia, así que deben leerse como una fotografía de ese momento.

## 3.2 Comparativa

Leyenda: ✅ sí · ⚠️ parcial o con condiciones · ❌ no · — no consta.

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

## 3.3 Observaciones

- **Otter.ai.** Es la referencia del sector en transcripción en directo. Permite preguntar a la IA sobre la reunión mientras ocurre, pero es el usuario quien tiene que preguntar: no propone preguntas por sí sola. Admite inglés, francés y castellano.
- **Fireflies.ai.** Es la más completa en ayuda en directo (*Live Assist*). Está muy orientada a equipos comerciales y a integrarse con CRM. Las funciones de IA consumen créditos.
- **Notta.** Se centra en transcribir (58 idiomas) y resumir. Su plan gratuito corta cada conversación a los 3 minutos, así que no sirve ni para probarla con una entrevista real.
- **tl;dv.** Es la más sólida en privacidad europea: aloja los datos en la UE y no entrena con ellos. Su fuerte es el análisis posterior (notas, clips, informes), no la ayuda durante la conversación.
- **Copilot en Teams.** Es la más cercana a nuestra idea de «sugerir preguntas»: tiene un prompt predefinido para sugerir preguntas de seguimiento. Pero funciona bajo demanda, solo dentro de Teams, solo con la licencia corporativa y sin un guion propio cargado.
- **Gemini en Meet.** Toma notas y genera un «resumen hasta ahora». Desde 2026 funciona también en reuniones presenciales desde el móvil. No sugiere preguntas, y la ayuda oficial solo garantiza algunos idiomas europeos.

## 3.4 Huecos que cubre la propuesta

1. **Todas procesan los datos en la nube.** Ninguna permite trabajar 100 % en local. En entrevistas con datos personales o sensibles (RRHH, investigación con participantes, periodismo con fuentes) eso complica el consentimiento y el cumplimiento del RGPD. El TFG funciona **en local por defecto**, con la nube solo como conector opcional y desacoplado.
2. **Ninguna sugiere preguntas de forma proactiva a partir de un guion o de documentos preparados.** Lo más parecido (Copilot, Fireflies) responde cuando se le pide y se apoya en la transcripción o en reuniones anteriores, no en el CV o la biografía del entrevistado. El TFG genera 2-3 preguntas por bloque combinando lo dicho con el material previo (RAG).
3. **Ninguna gestiona la cobertura de un guion.** No marcan qué temas previstos se han tratado y cuáles quedan pendientes. Es una necesidad básica de la entrevista semiestructurada, y el TFG la resuelve con el panel lateral de temas.
4. **La trazabilidad es limitada.** Ninguna explica de forma sistemática por qué sugiere algo, ni guarda un registro de sugerencias mostradas, usadas o descartadas. En el TFG cada sugerencia lleva su justificación («mencionó X», «tema del guion pendiente») y siempre queda en el log.
5. **Están pensadas para reuniones en línea, con un bot que se une a la llamada.** El caso del TFG es otro: una entrevista, a menudo presencial, con el portátil del entrevistador y una pantalla tipo teleprompter que se lee de un vistazo.
6. **Lo que sí aportan como referencia:** la transcripción en directo con texto parcial, las etiquetas de hablante y el resumen «hasta ahora» son funciones maduras y esperadas por el usuario. El TFG debe igualarlas con modelos locales, y esa es la parte que más medición exige (latencia, WER, DER).

En resumen, la transcripción en directo y el resumen ya son funciones maduras del mercado. Lo que este TFG aporta es su combinación con tres cosas que ninguna de las herramientas analizadas reúne: procesamiento local, sugerencias proactivas basadas en el material preparado por el entrevistador y trazabilidad de cada sugerencia.
