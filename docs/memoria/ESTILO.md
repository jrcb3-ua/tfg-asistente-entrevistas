# Estilo de redacción de la memoria

> Decidido el 2026-12-12 (tarjeta 0.6). Cámbialo si la escuela o el tutor indican otra cosa.

- **Persona:** impersonal o primera persona del plural moderada («se propone», «se ha medido», «proponemos»). Es la convención más habitual en las memorias de TFG de Ingeniería Informática en España.
- **Idioma:** castellano. Los términos técnicos en inglés se escriben en cursiva la primera vez y con su traducción o explicación: *streaming* (en flujo continuo), *prompt chaining* (encadenamiento de prompts), *speaker diarization* (diarización de hablantes).
- **Citas:** formato autor-año en el texto, p. ej. (Macháček *et al.*, 2023). La clave de `docs/tfg/BIBLIOGRAFIA.md` va entre corchetes en el borrador, p. ej. `[Machacek2023]`, para convertirla luego al estilo que exija la escuela (APA o IEEE).
- **Trazabilidad:**
  - toda cifra propia remite a su fichero de `docs/tfg/experimentos/`;
  - toda decisión propia remite a su ADR de `docs/tfg/DECISIONES.md`;
  - todo requisito se cita con su ID de `SPECS.md`.
- **Marcadores:** lo que falta se marca como `[PENDIENTE: …]` y nunca se rellena con suposiciones.
- **Formato de trabajo:** un fichero Markdown por capítulo en `docs/memoria/`. Al final se pasará a la plantilla oficial (LaTeX o Word).
