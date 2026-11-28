# ADR 0001. FastAPI para el backend y Next.js para el frontend

- **Estado:** aceptada
- **Fecha:** 2026-11-28

## Contexto

La versión de la hackathon era una sola app de Streamlit. Servía para una demo, pero mezclaba interfaz, lógica y llamadas al modelo en el mismo archivo, no tenía pruebas y no permitía una interfaz de chat a la medida (streaming, fuentes, sugerencias).

## Decisión

- **Backend en Python con FastAPI.** El ecosistema de IA (lectura de PDF, embeddings, clientes de modelos) es más maduro en Python. FastAPI da validación con Pydantic, documentación OpenAPI automática y soporte nativo para respuestas por streaming.
- **Frontend en Next.js con React y Tailwind CSS.** Permite una interfaz de chat propia, rápida y accesible.
- Se comunican por HTTP. El chat usa Server-Sent Events para transmitir la respuesta mientras se genera.

## Consecuencias

- Dos proyectos que se despliegan por separado, unidos con Docker Compose.
- El backend se puede probar sin interfaz y la interfaz se puede cambiar sin tocar el RAG.
- Hay que mantener el contrato de la API entre ambos (definido en `backend/app/schemas.py`).
