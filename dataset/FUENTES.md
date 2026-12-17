# Fuentes del dataset

> **Estado 14/12/2026: dataset completo (10/10).** Este documento se conserva como registro de las fuentes evaluadas; el detalle final está en `CATALOGO.md`.

## Herramienta de búsqueda y descarga

`dataset/herramientas/` contiene una imagen Docker con yt-dlp:
- `scripts\windows\tareas.ps1 -Accion youtube_buscar` → busca simulacros de entrevistas y guarda id, duración, canal y título en `D:\TFG\datos\busqueda_youtube.tsv`.
- `scripts\windows\tareas.ps1 -Accion youtube_descargar` → descarga solo el audio de las URL listadas en `D:\TFG\datos\descargas_youtube.txt` (formato `E07 https://...`) a `datos\originales\`, junto con sus metadatos (`.info.json`).

## Registro inicial (12/12/2026)

> 2026-12-12 · Tarjeta 0.5

Desde el entorno de Claude no se pueden descargar ficheros de estas webs: su red solo permite repositorios de paquetes. Por eso aquí tienes lo necesario para que los descargues tú, con la licencia ya comprobada. Después de descargarlos, Claude se encarga de convertirlos, recortarlos y catalogarlos.

## Resumen

| Fragmentos | Escenario | Fuente | Licencia | Esfuerzo |
|---|---|---|---|---|
| E04, E05 (y quizá E06) | I · Investigación cualitativa | Corpus «El habla de La Pola Siero», Zenodo | CC BY 4.0 ✅ | Bajo: descargar 2-3 WAV |
| E07, E08, E09 | T · Entrevista de trabajo | Grabación propia (*role-play*) | Propia, con consentimiento ✅ | Medio: 3 sesiones de 15 min |
| E06 / E10 | I o P | Alternativas de la lista B | Variable | Bajo-medio |

## A. Investigación cualitativa · Entrevistas semidirigidas de La Pola Siero (Asturias)

Entrevistas sociolingüísticas grabadas en 2014 por Cristina Bleorțu (Universität Zürich) siguiendo directrices del proyecto PRESEEA. Formato entrevistador-informante con temas preparados de antemano: es exactamente el escenario «entrevista de investigación con guion semiestructurado».

| Fragmento | Registro | Fichero | Tamaño | Licencia |
|---|---|---|---|---|
| E04 | «1. Pola de Siero: entrevista semidirigida» · https://zenodo.org/records/6409263 · DOI 10.5281/zenodo.6409263 | `Entrevista1.wav` | 221,8 MB | CC BY 4.0 |
| E05 | «3. Pola de Siero: entrevista semidirigida» · https://zenodo.org/records/6569792 | `3.wav` | 421,4 MB | CC BY 4.0 |
| E06 (opcional) | Busca la n.º 2 u otras de la serie en el perfil de la autora en Zenodo: https://zenodo.org/search?q=%22Pola%20de%20Siero%3A%20entrevista%20semidirigida%22 | — | — | Comprobar que sea CC BY |

**Qué hacer:**
1. Descarga cada WAV desde el botón *Download* de su registro y guárdalo en `D:\TFG\datos\originales\`.
2. Avísame. Yo los convierto a 16 kHz mono, elijo un tramo continuo de 10-20 minutos con dos voces bien diferenciadas y lo registro en `CATALOGO.md`.
3. Atribución obligatoria (para la memoria): *Bleorțu, C. (2022). Pola de Siero: entrevista semidirigida [audio]. Zenodo. DOI 10.5281/zenodo.6409263. Licencia CC BY 4.0.*

**A tener en cuenta:** es castellano de Asturias, con rasgos del asturiano. Aporta variedad de acento, que es bueno para evaluar el ASR. En la memoria hay que indicarlo, porque puede subir el WER respecto a castellano estándar.

## B. Entrevista de trabajo · Grabación propia (recomendado)

No he encontrado entrevistas de trabajo reales en castellano con licencia abierta. Es lógico: contienen datos personales de candidatos. La opción más limpia, legal y útil para el TFG es **grabar 3 simulaciones**:

- **Quién:** tú y otra persona (compañeros, familiares), alternando papeles si quieres más voces. Mejor si cada fragmento tiene un entrevistador distinto.
- **Material previo:** un CV ficticio pero realista y una oferta de empleo para cada candidato. Puedo generarlos yo en la tarjeta 2.5.
- **Guion:** preguntas típicas de selección (trayectoria, motivación, competencias, casos prácticos, salario y disponibilidad). Deja temas del CV sin preguntar a propósito, para comprobar si el sistema los sugiere.
- **Duración:** 12-15 minutos por entrevista.
- **Grabación:** con el micrófono del portátil, igual que en el uso real del sistema, en una sala tranquila. Guarda el fichero en `D:\TFG\datos\originales\`.
- **Consentimiento:** cada participante firma o graba al inicio una frase de consentimiento: «Acepto que esta conversación se grabe y se use en el TFG de [nombre], solo con fines académicos». Esto cubre el requisito de consentimiento del enunciado y sirve de ejemplo en la memoria.

Esto da 3 fragmentos (E07-E09) con licencia propia, material previo coherente y condiciones acústicas idénticas a las del uso real.

## C. Alternativas para E06 y E10

| Fuente | Escenario | Licencia | Comentario |
|---|---|---|---|
| Otra entrevista de la serie de Pola de Siero (Zenodo) | I | CC BY 4.0 | Primera opción para E06. |
| Repositorios institucionales con licencia abierta: Zenodo, Wikimedia Commons (categoría *Interviews*), Procomún (INTEF) | P / I | Comprobar caso a caso | Filtrar por «entrevista», idioma español y licencia CC BY o CC BY-SA. |
| YouTube con filtro de licencia Creative Commons (Buscar → Filtros → Características → Creative Commons) | P | CC BY (la única que ofrece YouTube) | Buscar «entrevista» y comprobar en la descripción que la licencia es «Creative Commons Reconocimiento». |
| Una cuarta grabación propia (por ejemplo, una entrevista a un profesor sobre su trayectoria, con su consentimiento) | P / I | Propia | La opción más segura si las anteriores fallan. |
| Corpus ESLORA (Universidade de Santiago) y PRESEEA | I | Acceso para investigación, bajo solicitud | Entrevistas semidirigidas con transcripción. Hay que pedir el audio a los coordinadores; útil si el tutor lo prefiere. |

## Checklist cuando tengas los ficheros
- [ ] Guardados en `D:\TFG\datos\originales\` con un nombre que identifique la fuente.
- [ ] URL y licencia anotadas para E01-E03 (vídeos de `Materiales`).
- [ ] Avisar a Claude para convertir, recortar y catalogar.
