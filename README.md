# tfg-asistente-entrevistas

**Asistente inteligente para entrevistas en tiempo real** · Trabajo Fin de Grado

Aplicación local que acompaña al entrevistador durante la entrevista:
- transcribe el audio e identifica quién habla;
- resume la conversación por bloques;
- sugiere preguntas de seguimiento justificadas por lo dicho y por la documentación previa (guion, biografía, CV).

Todo funciona en el propio portátil, sin enviar datos a la nube.

> **Estado:** Sprint 1 en curso. Arquitectura, interfaces, esquema de datos, banco de evaluación y borradores de referencia listos; pendientes la corrección manual de las referencias y las comparativas de ASR y diarización. Resumen del Sprint 0 en [`docs/tfg/RESUMEN_S0.md`](docs/tfg/RESUMEN_S0.md).

## Instalación (un comando)

Requisitos: **Docker Desktop** (en Windows, con WSL2) y, para usar la GPU, el controlador NVIDIA. No hace falta instalar Python: todo se ejecuta en un contenedor (ADR-001).

Token de Hugging Face (para pyannote): copia `.env.example` como `.env` y pega el token en `HF_TOKEN=`. El `.env` está en `.gitignore` y nunca se sube; los contenedores y `tareas.ps1` lo leen de ahí.

En Windows, todas las tareas pasan por `scripts\windows\tareas.ps1`, que arranca Docker Desktop si hace falta, lee el token del `.env` y deja un registro en `D:\TFG\datos\logs\<acción>.txt`:

```
powershell -ExecutionPolicy Bypass -File scripts\windows\tareas.ps1 -Accion <acción> [-Fragmentos E02,E05] [-Solo <regex>]
```

| Acción (Windows) | Equivalente en Linux / macOS | Qué hace |
|---|---|---|
| `instalar` | `docker compose build && docker compose run --rm pruebas` | Construye la imagen y ejecuta los tests |
| `pruebas` | `docker compose run --rm pruebas` | Solo los tests |
| `preanotar` | `docker compose run --rm app asistente referencias preanotar E01 …` | Borradores de referencia del dataset (tarjeta 1.7) |
| `todo` | las tres anteriores seguidas | Preparación completa de S1 |
| `comparativas` | `docker compose run --rm app asistente evaluar E02 E05 E07 --asr X --diarizador Y --acelerado` (por candidato) | Comparativas de ASR y diarización (tarjetas 1.1 y 1.2) |
| `s1final` | ídem, en tiempo real con `--asr whisper-la2-turbo --diarizador huella --agc` | Prueba en tiempo real de la combinación elegida |
| `youtube_buscar`, `youtube_descargar`, `candidatos` | `docker build` / `docker run` de `dataset/herramientas/` | Búsqueda, descarga y análisis de vídeos para el dataset |

Si quieres doble clic, crea un `.bat` local con esa línea: los `.bat` están en `.gitignore`.

Otras órdenes, siempre con `docker compose run --rm app asistente …`:

```
asistente info                                     equipo, GPU y versiones
asistente bd crear                                 crea la base de datos en /datos/app/asistente.db
asistente referencias validar E01 E02              valida referencias corregidas y genera los RTTM
asistente evaluar E02 E07 --asr X --diarizador Y   WER, DER, acierto de rol y latencia → docs/tfg/experimentos/evaluaciones/
```

Los datos (audio, referencias, base de datos) están **fuera del repositorio**, en `../../datos` (`D:\TFG\datos`), que el contenedor ve como `/datos`.

Desarrollo sin Docker (Linux/macOS, sin modelos): `uv sync && uv run pytest`.

## Mapa del repositorio

| Ruta | Contenido |
|---|---|
| `src/asistente/` | Código: `nucleo/` (modelos, puertos, orquestador), `audio/`, `asr/`, `diarizacion/`, `fusion/`, `bloques/`, `llm/`, `rag/`, `persistencia/`, `ui/`, `evaluacion/` |
| `tests/` | Tests (pytest) |
| `docs/tfg/ARQUITECTURA.md` | Arquitectura, diagramas de componentes, despliegue y secuencia, canal en tiempo real, privacidad |
| `docs/tfg/MODELO_DATOS.md` | Esquema de la base de datos y diagrama entidad-relación |
| `docs/tfg/SPECS.md` | Requisitos (62, con ID, criterios de aceptación y tarjeta de Trello) |
| `docs/tfg/DECISIONES.md` | Decisiones tecnológicas justificadas (ADR) |
| `docs/tfg/STACK.md` · `FEATURES_LOG.md` | Tecnologías en uso y registro de funcionalidades |
| `docs/tfg/experimentos/` | Mediciones reproducibles e informes del banco de evaluación |
| `docs/tfg/BIBLIOGRAFIA.md` · `ANALISIS_HERRAMIENTAS.md` | Estado del arte |
| `docs/memoria/` | Borradores de la memoria |
| `dataset/` | Catálogo del dataset, fuentes, normas de anotación y herramientas de descarga |
| `docker/`, `compose.yaml` | Entorno reproducible (imagen con CUDA) |
| `poc/` | Prueba de concepto del Sprint 0 (desechable) |

Los audios, el dataset y cualquier dato personal **no se guardan en este repositorio** (ver `.gitignore`).

## Gestión del proyecto
- Tablero Trello «TFG - Jose Ramon»: sprints S0-S6, con requisitos y dependencias en cada tarjeta.
- Normas del proyecto: `D:\TFG\CLAUDE.md`.
