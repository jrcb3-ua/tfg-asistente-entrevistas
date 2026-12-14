# Registro de decisiones (ADR)

> Última actualización: 2026-12-14

Cada decisión tecnológica o de diseño con alternativas se registra aquí con la skill `tfg-decision`: contexto, alternativas, criterios, comparativa con datos, decisión y consecuencias. Los resultados medidos están en `experimentos/`.

| ID | Decisión | Estado | Fecha | Tarjeta |
|----|----------|--------|-------|---------|
| ADR-001 | Ejecutar los modelos de IA en un contenedor Docker con GPU | Aceptada | 2026-12-14 | 0.3 |

## Decisiones previstas (de `SPECS.md`, RNF-15)

| Decisión | Tarjeta | Datos de partida ya disponibles |
|---|---|---|
| Lenguaje de programación | 1.4 | Recomendación del enunciado (Python) |
| Motor ASR en streaming | 1.1 | Bibliografía T1; `poc/poc_offline.py` listo para medir |
| Diarización en directo | 1.2 | PoC 0.3: los embeddings GE2E separan dos voces (acuerdo entre métodos > 93 %, RTF ≈ 0,013 en CPU) |
| Tecnología de interfaz y canal en tiempo real | 1.5 | — |
| BD relacional y base vectorial | 1.4 | — |
| Modelo LLM local y de embeddings | 3.2, 3.3 | — |
| Criterio de cierre de bloque | 4.1 | Bibliografía T3 |
| Método de detección de alucinaciones | 4.3 | Bibliografía T5 |

---

## ADR-001 · Entorno de ejecución de los modelos: contenedor Docker con GPU

- **Fecha:** 2026-12-14 · **Tarjeta:** 0.3 · **Requisitos:** RNF-16 (viabilidad en el equipo de referencia), RNF de latencia ≤ 3 s, ejecución local.
- **Contexto:** en el equipo de referencia (Windows 11, RTX 2060) PyTorch con CUDA no se puede cargar: Smart App Control bloquea sus DLL (`WinError 4551`). No admite excepciones, y desactivarlo es irreversible sin reinstalar Windows. El usuario no quiere modificar la configuración de seguridad del sistema y pide una solución válida para cualquier sistema.
- **Alternativas:**
  1. Desactivar Smart App Control y ejecutar en nativo → descartada por el usuario (cambia la seguridad del sistema de forma irreversible).
  2. Ejecutar solo en CPU en nativo → descartada: las DLL de PyTorch CPU tampoco están garantizadas frente a Smart App Control, y en CPU solo es viable Whisper *small* (ver experimento 2026-12-12, «Diferencia GPU / CPU»).
  3. **Contenedor Linux (Docker) con acceso a GPU** → elegida.
- **Criterios:** no tocar la configuración del sistema · portabilidad (Windows, Linux, macOS) · uso de la GPU · reproducibilidad para la evaluación y la defensa.
- **Decisión:** los modelos (ASR, diarización y, previsiblemente, el LLM) se ejecutan en contenedores Docker basados en Linux; con GPU NVIDIA usan CUDA (`--gpus all`, Docker Desktop + WSL2 en Windows), y sin ella caen a CPU.
- **Consecuencias:** + entorno reproducible y versionado (Dockerfile), + mismo comportamiento en cualquier sistema, + la imagen sirve de base para el backend definitivo. − Requiere Docker Desktop; − la primera construcción descarga unos 4-5 GB; − el acceso al micrófono desde el contenedor no es directo en Windows, así que en la arquitectura (1.6) la captura de audio irá en el cliente y se enviará al backend por red. **Confirmado con medidas (14/12/2026):** en Docker con la RTX 2060, RTF total 0,077 (turbo + pyannote); en CPU, pyannote supera 2,8 de RTF. Ver experimento 2026-12-12.
