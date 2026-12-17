# Experimento · Almacén vectorial y canal en tiempo real · 2026-12-14

- **Objetivo:** aportar datos a dos decisiones de la tarjeta 1.4/1.5: la base vectorial (ADR-004) y el canal backend → interfaz (ADR-005). Requisitos: RNF-01 (local), RNF-02 (intercambiable), RNF-04 (latencia), RF-43 (borrado completo de una entrevista).
- **Hardware:** entorno de Claude (contenedor Linux en la nube, 4 núcleos, sin GPU). Son operaciones de CPU ligeras; en el equipo de referencia (Ryzen 5 5600X) se esperan tiempos iguales o menores.
- **Software:** Python 3.12; sqlite-vec 0.1.9 (SQLite del sistema), chromadb 1.5.9, lancedb 0.42.1; FastAPI + uvicorn (websockets).

## A. Almacén vectorial

- **Datos:** 10 000 vectores aleatorios normalizados de 384 dimensiones (tamaño típico de un modelo de embeddings multilingüe pequeño), repartidos en 20 entrevistas. Equivale a un volumen muy superior al de una entrevista real (cientos de fragmentos de documentos y resúmenes).
- **Procedimiento:** misma secuencia para los tres motores: insertar todo, 200 consultas de los 5 vecinos más cercanos (coseno) **filtradas por entrevista**, comparar con la búsqueda exacta (recall@5), borrar una entrevista completa y comprobar que ya no aparece. Dos ejecuciones por motor.
- **Script:** reproducido en `docs/tfg/experimentos/scripts/bench_vectorial.py`.

| Criterio | sqlite-vec 0.1.9 | Chroma 1.5.9 | LanceDB 0.42.1 |
|---|---|---|---|
| Inserción de 10 000 vectores | 0,39-0,58 s | 3,84-3,86 s | 0,05 s |
| Consulta k=5 filtrada (mediana) | **0,37-0,57 ms** | 4,6-5,6 ms | 5,9-6,6 ms |
| Consulta k=5 filtrada (p95) | 0,46-0,67 ms | 6,0-6,3 ms | 6,6-8,5 ms |
| Recall@5 frente a búsqueda exacta | 1,00 (búsqueda exacta) | 0,999-1,00 (HNSW) | 1,00 |
| Borrar una entrevista | 29-30 ms | 102-125 ms | 2,6-2,8 ms |
| Tamaño en disco | 31,8 MB | 23,4 MB | 15,4 MB |
| Paquetes instalados (con numpy) | **2** | 84 | 16 |
| Almacenamiento | Mismo fichero `.db` que los datos relacionales | Directorio propio (SQLite + índice HNSW) | Directorio propio (formato Lance) |

**Lectura:** los tres son sobradamente rápidos (milisegundos frente a un presupuesto de segundos). La diferencia relevante no es el rendimiento sino la arquitectura: sqlite-vec guarda los vectores en la misma base SQLite que el resto de datos, con una sola dependencia, y permite borrar una entrevista (relacional + vectores) en una única transacción. Su búsqueda es exacta por fuerza bruta: a partir de cientos de miles de vectores convendría un índice aproximado, escala que este proyecto no alcanza.

## B. Canal WebSocket backend → interfaz

- **Procedimiento:** servidor FastAPI/uvicorn con un WebSocket que recibe bloques de 100 ms de PCM16 a 16 kHz (3 200 bytes, como enviará el navegador) y responde con un mensaje JSON de segmento (esquema de `src/asistente/ui/mensajes.py`). 600 idas y vueltas: 50 al ritmo real (una cada 100 ms) y 550 seguidas a carga máxima. Mismo equipo, interfaz de bucle local.

| Métrica | Valor |
|---|---|
| Ida y vuelta (mediana) | 0,10 ms |
| Ida y vuelta (p95) | 0,63 ms |
| Ida y vuelta (máximo) | 2,6 ms |

**Lectura:** el canal consume menos del 0,1 % del presupuesto de latencia de 3 s (RNF-04). **Límite de validez:** medido dentro de un contenedor Linux. En Windows, Docker Desktop reenvía el puerto del contenedor al anfitrión y añade algo de latencia; se volverá a medir de extremo a extremo en la tarjeta 2.4 con el navegador real.
