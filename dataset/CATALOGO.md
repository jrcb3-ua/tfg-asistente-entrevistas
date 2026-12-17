# Catálogo del dataset de entrevistas

> Última actualización: 2026-12-14 · Tarjetas 0.5 (A), 1.7 (B) y 2.5 (C)

Este fichero es la **fuente de verdad del dataset**. Los audios, transcripciones de referencia y material previo **no se suben al repositorio** (datos personales y derechos de autor); viven en `D:\TFG\datos\` y aquí solo se catalogan.

> Columna «Referencia»: 📝 borrador generado y pendiente de corrección manual (estado en `dataset/REVISION_BORRADORES.md`) · ✅ corregida y validada.

## Estructura de carpetas (fuera del repositorio)

```
D:\TFG\datos\
├── audio\          WAV 16 kHz mono, 16 bits (formato de trabajo de todo el sistema)
├── originales\     ficheros descargados tal cual (vídeo/audio original)
├── referencias\    transcripción corregida (.txt) y diarización (.rttm) por fragmento   [tarjeta 1.7]
└── material_previo\ CV, biografía, guion o notas por fragmento                         [tarjeta 2.5]
```

Conversión usada para todos los audios:
`ffmpeg -i ORIGINAL -vn -ac 1 -ar 16000 -c:a pcm_s16le datos/audio/EXX_nombre.wav`
(si el original dura más de 20 min, se recorta con `-ss inicio -t duración` antes de `-vn`).

## Requisitos del dataset (enunciado del TFG)

- 10 fragmentos de 10-20 minutos.
- Cubrir los 3 escenarios: **(T)** entrevista de trabajo con CV · **(P)** entrevista periodística a alguien con biografía conocida · **(I)** entrevista de investigación cualitativa con guion semiestructurado.
- Licencia que permita su uso.
- Referencia corregida a mano con hablantes y material previo regenerado para cada fragmento.

## Estado: 10 de 10 fragmentos disponibles (audio) y 10 de 10 referencias revisadas · reparto P = 3, I = 3, T = 4

| ID | Escenario | Fuente | Duración | Hablantes | Licencia | Audio WAV | Referencia (1.7) | Material previo (2.5) |
|---|---|---|---|---|---|---|---|---|
| E01 | P | *El Sentido de la Birra*, «Sorbito #ESDLB 718»: Ricardo Moya y Alberto Núñez Feijóo · canal El Sentido De La Birra con Ricardo Moya y Podimo España · https://www.youtube.com/watch?v=sj6pE0pVtIA | 13:07 | 2 | ✅ Uso autorizado por el tutor (nota 1) | ✅ | ✅ revisada (17/12) | ⏳ (biografía) |
| E02 | P | *El Sentido de la Birra*, «Sorbito #ESDLB 693»: Ricardo Moya y Kase.O · canal El Sentido De La Birra con Ricardo Moya · https://www.youtube.com/watch?v=xlUkXQUK86E | 9:59 | 2 | ✅ Uso autorizado por el tutor (nota 1) | ✅ | ✅ revisada (15/12) | ⏳ (biografía) |
| E03 | P | «La teoría del internet muerto: ¿y si llevas años hablando con la nada? – Experto lo cuenta» · canal The Wild Project · https://www.youtube.com/watch?v=BswjKT9T2_w | 13:17 | 2 | ✅ Uso autorizado por el tutor (nota 1) | ✅ | ✅ revisada (17/12) | ⏳ (biografía / perfil del experto) |
| E04 | I | Pola de Siero, entrevista semidirigida n.º 1 (Bleorțu, Zenodo, DOI 10.5281/zenodo.6409263) · tramo 02:00-17:00 | 15:00 | 2 | ✅ CC BY 4.0 | ✅ | ✅ revisada (17/12) | ⏳ (guion semiestructurado) |
| E05 | I | Pola de Siero, entrevista semidirigida n.º 3 (Bleorțu, Zenodo, https://zenodo.org/records/6569792) · tramo 05:00-20:00 | 15:00 | 2 | ✅ CC BY 4.0 | ✅ | ✅ revisada (15/12) | ⏳ (guion semiestructurado) |
| E06 | I | Pola de Siero, entrevista semidirigida n.º 3 (misma grabación que E05, otro tramo) · tramo 58:30-73:30 | 15:00 | 2 | ✅ CC BY 4.0 | ✅ | ✅ revisada (17/12) | ⏳ (guion semiestructurado) |
| E07 | T | «Entrevista de trabajo 100% real programador informático FULL-STACK Drupal grabada en directo» · canal Alex Webmultimedia · https://www.youtube.com/watch?v=ge0yzJc2Inc · tramo 04:30-19:30 | 15:00 | 2 | ✅ Uso autorizado por el tutor (nota 1) | ✅ | ✅ revisada (15/12; 29 % excluido) | ⏳ (CV + oferta) |
| E08 | T | «Entrevista de selección de personal (Juego de Roles)» · canal Kimberlyn Ramos · https://www.youtube.com/watch?v=H4b7WfMvj18 · tramo 00:00-15:00 | 15:00 | 2 | ✅ Uso autorizado por el tutor (nota 1) | ✅ | ✅ revisada (17/12) | ⏳ (CV + oferta) |
| E09 | T | «Entrevista de Reclutamiento (Role Playing)» · canal Gabriela Puerta (2017) · https://www.youtube.com/watch?v=K5vsaeWXYfs · vídeo completo 00:00-14:47 · **sustituye el 17/12 al E09 original (nota 7)** | 14:47 | 2 | ✅ Uso autorizado por el tutor (nota 1) | ✅ | ✅ revisada (17/12) | ⏳ (CV + oferta) |
| E10 | T | «Así es una ENTREVISTA TÉCNICA para DESARROLLADOR JUNIOR» · canal diegoveloper · https://www.youtube.com/watch?v=QHhRaiDeAB8 · tramo 00:30-15:30 | 15:00 | 2 | ✅ Uso autorizado por el tutor (nota 1) | ✅ | ✅ revisada (17/12) | ⏳ (CV + oferta) |

Reparto objetivo: P = 3-4, I = 3, T = 3. Variedad deseable: voces masculinas y femeninas, distintos acentos y condiciones acústicas (estudio, sala, teléfono).

### Detalle de los fragmentos disponibles

| ID | Fichero original (`D:\TFG\Materiales`) | Fichero de trabajo | Formato original | Nivel medio / pico | Condiciones acústicas |
|---|---|---|---|---|---|
| E01 | `Feijóo y Moya plantean dos visiones diferentes del fascismo _ Sorbito #ESDLB 718.mp4` | `datos\audio\E01_feijoo_moya.wav` | MP4 H.264 720p, AAC 44,1 kHz estéreo | −18,0 dB / 0,0 dB | Estudio de videopodcast, dos micrófonos, voz limpia |
| E02 | `KASE.O reflexiona sobre Política y la pérdida de la Empatía Humana _ Sorbito de #ESDLB 693.mp4` | `datos\audio\E02_kaseo_moya.wav` | MP4 H.264 720p, AAC 44,1 kHz estéreo | −17,5 dB / −0,1 dB | Igual que E01 |
| E03 | `La teoría del INTERNET MUERTO  ¿y si llevas años hablando con la nada  - Experto lo cuenta.mp4` | `datos\audio\E03_internet_muerto.wav` | MP4 H.264 720p, AAC 44,1 kHz estéreo | −24,0 dB / −4,4 dB | Nivel más bajo que E01-E02; revisar si hay música de fondo |
| E04 | `datos\originales\Entrevista1.wav` (Zenodo) | `datos\audio\E04_pola_siero_1.wav` | WAV 44,1 kHz mono, 41:55 | −26,9 dB / 0,0 dB | Grabación de campo en interior; entrevistado domina el turno (≈ 80 % / 20 % según la diarización de la PoC) |
| E05 | `datos\originales\3.wav` (Zenodo) | `datos\audio\E05_pola_siero_3.wav` | WAV 44,1 kHz mono, 79:38 | −19,3 dB / 0,0 dB | Grabación de campo en interior; reparto de voz más equilibrado (≈ 60 % / 40 %) |
| E06 | `datos\originales\3.wav` (Zenodo) | `datos\audio\E06_pola_siero_3b.wav` | WAV 44,1 kHz mono | −18,6 dB / 0,0 dB | Igual que E05 (mismos hablantes, otra parte de la conversación) |
| E07 | `datos\originales\E07_youtube.webm` | `datos\audio\E07_trabajo_drupal.wav` | Opus 48 kHz (YouTube) | −23,1 dB / 0,0 dB | Entrevista real por videollamada (empresa y candidato); reparto ≈ 59 % / 41 % |
| E08 | `datos\originales\E08_youtube.webm` | `datos\audio\E08_trabajo_rrhh_roleplay.wav` | Opus 48 kHz (YouTube) | **−39,6 dB** / −13,9 dB | Juego de roles universitario grabado con poco nivel: caso acústico difícil (se mantiene a propósito, sin normalizar) |
| E09 | `datos\originales\E09_youtube.webm` | `datos\audio\E09_trabajo_reclutamiento.wav` | Opus 48 kHz (YouTube) | −17,4 dBFS de media | Juego de roles de selección de personal; 2 voces presentes en todo el vídeo, reparto 63 % / 37 %, 92 % de voz |
| E10 | `datos\originales\E10_youtube.webm` | `datos\audio\E10_trabajo_dev_junior.wav` | Opus 48 kHz (YouTube) | −22,6 dB / 0,0 dB | Entrevista técnica simulada con candidato real (puesto de desarrollador junior); reparto ≈ 77 % / 23 % |

Resultado de la diarización automática de la prueba de concepto (útil como pre-anotación para 1.7): el hablante mayoritario ocupa el 83,5 % (E01), el 69,6 % (E02) y el 84,1 % (E03) del tiempo de voz. Ver `docs/tfg/experimentos/2026-12-12_poc_offline.md`.

### Notas

1. **Licencia de E01-E03 (y vídeos de YouTube en general).** Son vídeos de YouTube con la licencia estándar de la plataforma. El tutor ha autorizado expresamente (14/12/2026) usar en el TFG materiales extraídos de cualquier plataforma de internet. Aun así, el audio no se redistribuye ni se sube al repositorio, y en la memoria se cita cada vídeo con su canal y URL.
2. **Selección de tramos de E04 y E05.** Las grabaciones originales duran 42 y 80 min. Se eligió un tramo continuo de 15 min, evitando los primeros minutos (presentación y preparación), a partir de la diarización automática de la PoC (Resemblyzer): proporción de voz y reparto entre los dos hablantes por ventanas de 15 min.
3. **Atribución obligatoria de E04 y E05 (CC BY 4.0):** Bleorțu, C. (2022). *Pola de Siero: entrevista semidirigida* [audio]. Zenodo. Castellano de Asturias con rasgos del asturiano: indicarlo al analizar el WER.

## Plantilla de ficha por fragmento (completar en 1.7 y 2.5)

```
### EXX · Título
- Escenario: T / P / I
- Fuente y URL:
- Licencia y atribución:
- Recorte: hh:mm:ss → hh:mm:ss (duración)
- Hablantes: ENTREVISTADOR (nombre o rol), ENTREVISTADO (nombre o rol)
- Referencia: referencias/EXX.txt · referencias/EXX.rttm · revisada por: ___ el ___
- Material previo: material_previo/EXX_cv.pdf / _biografia.docx / _guion.txt
- Temas esperados (tratados): …
- Temas esperados (no tratados, para probar sugerencias): …
- Observaciones acústicas:
```

4. **Selección de E06-E10 (14/12/2026).** Las entrevistas de trabajo se buscaron en YouTube con `scripts\windows\tareas.ps1 -Accion youtube_buscar` (8 búsquedas, 159 vídeos; resultado en `datos\busqueda_youtube.tsv`). Se preseleccionaron 7 candidatos en castellano con dos interlocutores y se descargó solo el audio (`scripts\windows\tareas.ps1 -Accion youtube_descargar`). Tras la diarización automática se descartaron dos: uno en inglés y otro que era casi un monólogo (92 % de una voz, 5 turnos). Queda como reserva un simulacro técnico de TodoCode (`RESERVA_todocode_youtube.webm`, 38 min, reparto 50/50). E06 se toma de otro tramo de la grabación de E05 porque Zenodo no permitió localizar automáticamente la entrevista n.º 2 de la serie; si se consigue más adelante, puede sustituirla para ganar variedad de voces.
5. **Por qué no audio sintético.** Se valoró generar las entrevistas de trabajo con IA (TTS). Se descartó porque el enunciado pide «podcasts o medios» y porque la voz sintética carece de ruido, solapes, titubeos y variación acústica, lo que daría un WER y un DER optimistas y poco representativos.
6. **Variedad conseguida:** castellano de España (incluido el de Asturias) y variedades latinoamericanas (E08-E10); estudio de podcast, grabación de campo, videollamada y grabación doméstica de bajo nivel; voces masculinas y femeninas.
7. **Sustitución de E09 (17/12/2026).** Al corregirlo, el autor comprobó que el E09 original («(Roll Play) Entrevista de selección de personal a Gerente en Gestión Humana», canal Gabriel Coronado) encadenaba varias entrevistas en el mismo tramo y tenía muy mala calidad de audio. Se apartó a `datos\descartados\E09_antiguo\` sin borrarlo.
   - **Candidatas.** Se descargaron 4 entrevistas de trabajo en castellano de la búsqueda de S0, priorizando la selección de personal, porque E07 y E10 ya son entrevistas técnicas.
   - **Análisis.** Se analizaron con pyannote community-1 permitiendo hasta 6 voces (`scripts\windows\tareas.ps1 -Accion candidatos`, `docs/tfg/herramientas/analizar_candidatos.py`; registro en `datos\logs\sustituir_e09.txt`):

     | Candidata | Duración | Nivel | Voces | Veredicto |
     |---|---|---|---|---|
     | **CAND1** «Entrevista de Reclutamiento (Role Playing)» | 14,8 min | −17,4 dBFS | 2, presentes de principio a fin (63 % / 37 %) | **Elegida** |
     | CAND2 «Psicología organizacional: Ejemplo de entrevista de selección de personal» | 14,2 min | −32,4 dBFS | 4, que se relevan por tramos | Varias entrevistas seguidas: descartada |
     | CAND3 «Entrevista simulada de Angular 5+ años» | 34,6 min | −24,1 dBFS | 2 (51 % / 47 %) | Válida, pero técnica: queda de reserva |
     | CAND4 «Role Play: Selección, entrevista y contratación del personal» | 29,4 min | −37,8 dBFS | 4, que se relevan por tramos | Varias escenas: descartada |

   - **Criterio de selección.** Se añade: una sola entrevista continua (ninguna voz principal aparece solo en una parte del vídeo).