# Arquitectura del asistente de entrevistas

> Última actualización: 2026-12-14 · Tarjetas 1.4 y 1.5 · Requisitos: RNF-01, RNF-02, RNF-05, RNF-10, RNF-11, RNF-15

Este documento describe cómo se organiza el sistema y por qué. Las decisiones con alternativas están en `DECISIONES.md` (ADR-001 a ADR-005) y las medidas en `experimentos/`.

## 1. Visión general

El sistema funciona en el portátil del entrevistador y tiene tres momentos, como el esquema de `Materiales/esquema_funcionamiento.svg`:

1. **Antes de la entrevista:** se crean la entrevista y sus participantes, se suben los documentos (guion, biografía, CV, notas), se trocean e indexan (RAG) y se extraen los temas a cubrir.
2. **En directo:** el audio se transcribe y se diariza en paralelo; la fusión temporal produce segmentos; un detector de bloques cierra bloques conversacionales; el LLM, con una cadena de prompts, resume cada bloque, actualiza el resumen global, marca temas cubiertos y propone preguntas con justificación.
3. **Después:** revisión y edición de la transcripción, resumen final y exportación.

```mermaid
flowchart LR
    subgraph Navegador["Navegador (interfaz, ADR-005)"]
        V1[Inicio] --- V2[Preparación] --- V3[Directo] --- V4[Revisión] --- V5[Configuración] --- V6[Evaluación]
        MIC((Micrófono<br/>getUserMedia))
    end

    subgraph Backend["Backend Python en Docker con GPU (ADR-001, ADR-002)"]
        API[FastAPI<br/>REST + WebSocket]
        ORQ[Orquestador de sesión<br/>asyncio]
        subgraph Puertos["Puertos (interfaces)"]
            P1[FuenteAudio]
            P2[MotorASR]
            P3[Diarizador]
            P4[ProveedorLLM]
            P5[ProveedorEmbeddings]
            P6[AlmacenVectorial]
        end
        FUS[Fusión temporal] --> BLQ[Detector de bloques] --> CAD[Cadena de prompts]
        DOC[Ingesta de documentos<br/>troceado + embeddings]
        EVA[Banco de evaluación<br/>WER · DER · latencia]
    end

    subgraph Datos["Datos locales (fuera del repositorio)"]
        DB[(SQLite: relacional + vectores<br/>ADR-003, ADR-004)]
        AUD[(Audio solo con<br/>consentimiento)]
    end

    LLM[Ollama<br/>LLM local]
    NUBE[Conector nube<br/>desactivado por defecto]

    MIC -- PCM 16 kHz por WebSocket --> API
    API <--> ORQ
    ORQ --> P1 & P2 & P3
    ORQ --> FUS
    CAD --> P4 --> LLM
    P4 -. opcional, con aviso .-> NUBE
    DOC --> P5 --> P6 --> DB
    CAD --> P6
    ORQ --> DB
    ORQ --> AUD
    API -- mensajes JSON --> V3
    EVA --> ORQ
```

## 2. Estilo arquitectónico: núcleo + puertos + adaptadores

El núcleo (`src/asistente/nucleo/`) no conoce ningún proveedor concreto. Cada dependencia externa entra por un **puerto** (un `Protocol` de Python en `nucleo/puertos.py`) y se conecta con un **adaptador**. Cambiar Whisper por otro motor, Ollama por un LLM en la nube o sqlite-vec por otra base vectorial consiste en escribir un adaptador y seleccionarlo en la configuración (RNF-02).

| Puerto | Responsabilidad y contrato | Adaptadores previstos | Fake para tests |
|---|---|---|---|
| `FuenteAudio` | Bloques de 16 kHz mono, consecutivos y sin huecos; las fuentes en tiempo real entregan cada bloque cuando ha sonado | `FuenteArchivo` (RF-10), `FuenteMicrofono` (nativo), `FuenteNavegador` (WebSocket, 2.1) | `FuenteArchivo` con audio sintético |
| `MotorASR` | Recibe bloques y devuelve eventos de texto **parciales** (sustituibles) o **confirmados** (definitivos, nunca se retractan) | faster-whisper + LocalAgreement, SimulStreaming, Vosk (1.1) | `ASROraculo` |
| `Diarizador` | Turnos de hablante en línea; admite registrar la huella de voz del entrevistador | diart, Streaming Sortformer, verificación por huella (1.2) | `DiarizadorOraculo` |
| `ProveedorLLM` | Generación con presupuesto de tokens explícito; informa de tokens, tiempo y coste; declara si es local | Ollama (3.2); conector nube de ejemplo (RNF-03) | `LLMFalso` (con espera configurable) |
| `ProveedorEmbeddings` | Vectores normalizados de dimensión fija | modelo multilingüe local (3.3) | `EmbeddingsHash` |
| `AlmacenVectorial` | k vecinos por coseno filtrando por entrevista; borrado completo de una entrevista (RF-43) | `AlmacenSqliteVec` (ADR-004) | `AlmacenMemoria` |

Los tests de `tests/test_arquitectura.py` comprueban que cada fake cumple su puerto.

## 3. Despliegue en el equipo de referencia

```mermaid
flowchart TB
    subgraph Windows["Windows 11 · Ryzen 5 5600X · RTX 2060 12 GB · 16 GB RAM"]
        NAV[Navegador<br/>http://localhost:8000]
        subgraph DD["Docker Desktop (WSL2)"]
            C1["Contenedor app<br/>Python 3.12 + FastAPI<br/>ASR + diarización (CUDA)"]
            C2["Contenedor Ollama<br/>LLM local (CUDA)"]
        end
        VOL[("D:\TFG\datos\app<br/>SQLite + audios con consentimiento")]
    end
    NAV <-- "HTTP + WebSocket :8000" --> C1
    C1 <-- "HTTP :11434 (red interna)" --> C2
    C1 --- VOL
```

- Todo se ejecuta en el equipo; ningún dato sale de él con la configuración por defecto (RNF-01).
- El navegador captura el micrófono: un contenedor en Windows no tiene acceso directo al micrófono, mientras que `getUserMedia` funciona en `localhost` y permite elegir el dispositivo (RF-09, RF-35).
- **Presupuesto de VRAM (12 GB):** Whisper turbo en fp16 ≈ 1,5-2 GB, pyannote ≈ 1 GB, LLM de 7-8 B cuantizado a 4 bits ≈ 5-6 GB. Cabe con margen; se medirá en 3.2.
- Los datos viven en un volumen fuera del repositorio (`.gitignore`, RNF-12).

## 4. Sesión en directo: orquestador

El orquestador (`nucleo/orquestador.py`) coordina la sesión con `asyncio`. Su objetivo de diseño es que **nada de lo que haga el LLM pueda retrasar la transcripción** (RNF-05).

```mermaid
sequenceDiagram
    autonumber
    participant N as Navegador
    participant F as FuenteAudio
    participant A as MotorASR (hilo)
    participant D as Diarizador (hilo)
    participant U as Fusión
    participant B as Detector de bloques
    participant Q as Cola LLM (acotada)
    participant L as ProveedorLLM (tarea async)
    participant DB as SQLite

    N->>F: bloque PCM de 100 ms (WebSocket)
    par en paralelo
        F->>A: bloque (cola sin límite)
        A-->>N: segmento parcial / confirmado
    and
        F->>D: bloque (cola sin límite)
        D->>U: turnos de hablante
    end
    A->>U: evento confirmado
    U->>DB: Segmento (texto, hablante, tiempos, confianza)
    U-->>N: segmento con rol
    U->>B: segmento
    alt el bloque se cierra (tiempo, turnos o cambio de tema)
        B->>Q: put_nowait(bloque) · si está llena se descarta el más antiguo
        Q->>L: siguiente trabajo
        L->>L: ① resumir ② detectar ③ consultar RAG ④ generar ⑤ filtrar
        L->>DB: resumen, temas, sugerencias + justificación (log)
        L-->>N: resumen, temas cubiertos, preguntas sugeridas
    end
```

**Garantías y cómo se consiguen:**

| Garantía | Mecanismo | Evidencia |
|---|---|---|
| El audio no se pierde | Colas sin límite entre la fuente y ASR/diarización | — |
| El cómputo del ASR no congela la interfaz | ASR y diarización en hilos (`asyncio.to_thread`) | — |
| Un LLM lento no retrasa el texto (RNF-05) | El LLM solo recibe trabajos con `put_nowait` en una cola acotada; si se llena se descarta el trabajo más antiguo y se avisa | `test_llm_lento_no_bloquea_la_transcripcion`: con un LLM 4 veces más lento que el ritmo de bloques, el retraso del texto confirmado no aumenta |
| La ventana de contexto está acotada (RNF-06) | Cada llamada recibe bloque actual + resumen global + fragmentos RAG + estado de temas, nunca la transcripción completa | Se implementa en 4.1 |

La política de cierre de bloques del esqueleto es provisional (cada N segundos); la definitiva y su justificación se deciden en la tarjeta 4.1.

## 5. Datos

- **Relacional (SQLite, ADR-003):** entrevistas, participantes, documentos, temas, segmentos, bloques, sugerencias, log y consentimientos. Esquema y diagrama entidad-relación en `docs/tfg/MODELO_DATOS.md` (tarjeta 1.6).
- **Vectorial (sqlite-vec, ADR-004):** fragmentos de documentos y resúmenes de bloque, en el mismo fichero SQLite. Así, borrar una entrevista elimina sus datos relacionales y sus vectores en una sola transacción (RF-43).
- **Audio:** solo se guarda si hay consentimiento explícito registrado (RF-14, RF-41).

## 6. Canal en tiempo real backend → interfaz

WebSocket con mensajes JSON versionados (ADR-005). Esquema en `src/asistente/ui/mensajes.py`:

| `tipo` | Sentido | Contenido | Requisitos |
|---|---|---|---|
| `segmento` | backend → UI | id, texto, inicio, fin, rol, confirmado, confianza. Un parcial con el mismo id se sustituye | RF-11, RF-29 |
| `sugerencia` | backend → UI | id, texto, justificación, fuentes (IDs trazables), estado | RF-19, RF-20, RF-26 |
| `tema` | backend → UI | id, título, pendiente / cubierto | RF-22, RF-30 |
| `resumen` | backend → UI | ámbito (bloque / global), texto | RF-16, RF-17 |
| `estado` | backend → UI | grabando, tiempo de audio, latencia, avisos | RNF-04 |
| `accion_sugerencia` | UI → backend | fijar / usar / descartar | RF-27 |
| audio binario | UI → backend | PCM16 mono 16 kHz en bloques de 100 ms | RF-09 |

La interfaz ignora los tipos que no conoce y cada mensaje lleva `v` (versión del esquema), para poder evolucionarlo sin romper clientes.

## 7. Privacidad: local frente a nube

Las entrevistas contienen datos personales y a veces sensibles (opiniones, salud, datos de candidatos). Por eso:

| Aspecto | Procesamiento local (por defecto) | Servicio en la nube (conector opcional) |
|---|---|---|
| Dónde están los datos | Solo en el portátil | Salen a un tercero (encargado del tratamiento, art. 28 RGPD) |
| Base jurídica e información | Consentimiento del entrevistado para grabar y transcribir (RF-41) | Además: contrato de encargo, información sobre el destinatario y, si está fuera del EEE, garantías para la transferencia internacional |
| Retención y borrado | Controlados por la aplicación (RF-43) | Dependen de la política del proveedor; difícil de verificar |
| Coste | Hardware propio; coste marginal cero | Pago por uso (tokens, minutos de audio) |
| Calidad y latencia | Limitadas por la GPU local | Modelos mayores; latencia de red variable |

Decisión de diseño: solo se implementa la versión local. El puerto `ProveedorLLM` permite añadir un conector en la nube, que viene **desactivado por defecto** y muestra un aviso de privacidad al activarse (RNF-03). Otras medidas: contraseña con hash seguro (RF-42, RNF-13), audio guardado solo con consentimiento (RF-14) y ningún dato ni secreto en el repositorio (RNF-12).

## 8. Decisiones que afectan a la arquitectura

| ADR | Decisión | Estado |
|---|---|---|
| ADR-001 | Modelos en contenedor Docker con GPU | Aceptada |
| ADR-002 | Python 3.12 como lenguaje | Aceptada |
| ADR-003 | SQLite como base de datos relacional | Aceptada |
| ADR-004 | sqlite-vec como base vectorial | Aceptada |
| ADR-005 | Interfaz web local (FastAPI + navegador) con WebSocket | Aceptada |
| — | Motor ASR en streaming (1.1), diarización en línea (1.2), LLM y embeddings (3.2, 3.3) | Pendientes de medir con las referencias del dataset |
