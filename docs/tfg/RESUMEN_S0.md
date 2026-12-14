# Resumen del Sprint 0 · Fundamentos e investigación

> 2026-12-12

## De un vistazo

| Tarjeta | Resultado | Estado | Dónde está |
|---|---|---|---|
| 0.1 Estado del arte y bibliografía | 33 referencias comprobadas, de 4 a 8 por tema | ✅ Hecha | `docs/tfg/BIBLIOGRAFIA.md` |
| 0.2 Análisis de herramientas | 6 herramientas × 10 criterios + 6 huecos que cubre el TFG | ✅ Hecha | `docs/tfg/ANALISIS_HERRAMIENTAS.md` |
| 0.3 Prueba de concepto | Diarización ejecutada en 3 entrevistas; transcripción + diarización ejecutadas en tu equipo con Docker y GPU (RTF 0,077) | ✅ Hecho (14/12) | `poc/`, `docs/tfg/experimentos/2026-12-12_poc_offline.md` |
| 0.4 Requisitos | 43 funcionales + 19 no funcionales, todos enlazados a una tarjeta | ✅ Hecha | `docs/tfg/SPECS.md` + campo «Requisitos» de cada tarjeta |
| 0.5 Dataset (A) | 10/10 fragmentos de 15 min (P = 3, I = 3, T = 4) convertidos, recortados y catalogados | ✅ Hecho (14/12) | `dataset/CATALOGO.md`, `dataset/FUENTES.md` |
| 0.6 Memoria S0 | Capítulos 1-4 en borrador | ✅ Hecha | `docs/memoria/` |

## Lo más importante que hemos aprendido

1. **El hueco del TFG está claro.** Las seis herramientas comerciales procesan en la nube. Ninguna sugiere preguntas a partir del guion o del CV, ni lleva la cuenta de los temas cubiertos. Esa es la aportación del proyecto.
2. **La diarización no será el cuello de botella.** Con embeddings de voz, dos interlocutores se separan de forma estable: tres algoritmos distintos coinciden en más del 93 % de las ventanas. Además, en CPU se procesa a unas 80 veces la velocidad del tiempo real. Lo caro serán el ASR y el LLM.
3. **La huella de voz del entrevistador es una buena línea base** para la comparativa de diarización (1.2). Es sencilla, local y aprovecha que el entrevistador es conocido.
4. **La ventana de contexto tiene solución documentada en la literatura:** resumir por bloques con un resumen global acumulado y recuperar lo antiguo por RAG (Summ^N, «Lost in the Middle», MemGPT).
5. **Primer problema real resuelto:** el clustering aglomerativo con enlace medio dio un resultado absurdo (99,9 % / 0,1 %). Se corrigió con Ward sobre embeddings normalizados. Queda documentado para la memoria.

## Lo que necesito de ti para cerrar el S0 del todo

| # | Qué | Tiempo | Instrucciones |
|---|---|---|---|
| 1 | ~~Ejecutar `poc/poc_offline.py` en tu portátil~~ **Hecho el 14/12 con `EJECUTAR_POC_DOCKER.bat`** | — | `poc/README.md` (incluye cómo sacar el token de Hugging Face) |
| 2 | ~~Descargar 2 entrevistas de Zenodo~~ **Hecho el 14/12** | — | `dataset/FUENTES.md`, apartado A |
| 3 | ~~Grabar 3 simulaciones~~ **No necesario: 4 entrevistas de trabajo obtenidas de YouTube el 14/12** | — | `dataset/FUENTES.md`, apartado B |
| 4 | ~~Anotar las URL de los vídeos~~ **Hecho el 14/12** | — | `dataset/CATALOGO.md`, nota 1 |
| 5 | ~~Consultar al tutor~~ **Autoriza materiales de cualquier plataforma (14/12)** | — | `dataset/CATALOGO.md`, nota 1 |

Cuando tenga el punto 1 completo el informe del experimento y RNF-16. Con los puntos 2-4, convierto, recorto y catalogo los audios.

## Decisiones tomadas sin preguntarte (cámbialas si no te encajan)
- **Ubicación de los datos:** `D:\TFG\datos\` (audio, originales, referencias, material previo), fuera del repositorio.
- **Formato de trabajo del audio:** WAV 16 kHz mono 16 bits.
- **Estilo de la memoria:** impersonal o primera persona del plural, citas autor-año (`docs/memoria/ESTILO.md`).
- **Umbrales sin datos todavía** (WER, DER, alucinaciones): quedan «por fijar tras el ADR». La latencia se fija en ≤ 3 s, como dice el enunciado.
- **Escenario de cada vídeo:** los 3 de `Materiales` cuentan como **periodística**. El de «internet muerto» es una entrevista a un experto; si prefieres contarlo como investigación, se cambia en el catálogo.

## Sobre Git
No he hecho ningún commit ni ninguna operación con el repositorio remoto. Los ficheros nuevos están sin confirmar en `D:\TFG\proyecto\tfg-asistente-entrevistas`. Cuando los revises:
```
git add .
git commit -m "Sprint 0: requisitos, bibliografía, análisis, PoC y documentación"
git push
```
Antes de hacer `git add`, comprueba con `git status` que no aparece ningún audio (el `.gitignore` ya los excluye).
