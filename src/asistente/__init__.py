"""Asistente inteligente para entrevistas en tiempo real (TFG).

Paquetes:
    nucleo        modelos de datos, puertos (interfaces) y orquestador de la sesión en directo
    audio         fuentes de audio (archivo en tiempo real, micrófono, navegador)
    asr           motores de reconocimiento de voz en streaming
    diarizacion   identificación de hablantes en línea
    fusion        unión temporal de texto y hablantes en segmentos
    bloques       detección de bloques conversacionales
    llm           proveedores de modelos de lenguaje y cadena de prompts
    rag           embeddings, troceado de documentos y almacén vectorial
    persistencia  base de datos relacional (SQLite)
    ui            servidor web y mensajes del canal en tiempo real
    evaluacion    banco de evaluación (WER, DER, latencia) y pre-anotación del dataset
"""

__version__ = "0.1.0"
