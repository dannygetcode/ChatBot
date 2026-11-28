# Requisitos de MikhailAI

MikhailAI es un asistente virtual para la ciudadanía de un municipio. Responde preguntas sobre trámites, servicios, movilidad y eventos usando **solo la información de documentos cargados por la alcaldía**, y dice de qué documento sacó cada respuesta.

Este documento define el alcance de la versión 1. La versión de la hackathon (2024) está en la etiqueta [`v0-hackathon`](https://github.com/dannygetcode/ChatBot/tree/v0-hackathon).

## Actores

| Actor | Necesidad |
|---|---|
| Ciudadano | Resolver una duda sobre un trámite o servicio sin hacer fila ni llamar |
| Funcionario de la alcaldía | Cargar y actualizar los documentos con los que responde el asistente |
| Administrador | Ver qué preguntan los ciudadanos y qué preguntas quedan sin respuesta |

## Historias de usuario

### HU-01. Preguntar en lenguaje natural (fase 1)

Como ciudadano, quiero escribir mi pregunta con mis palabras para no tener que buscar en el sitio web.

- La respuesta empieza a mostrarse en menos de 3 segundos con un modelo en la nube (se transmite por partes).
- El asistente conserva el contexto de la conversación (hasta 10 mensajes anteriores).
- Responde en español, con un tono claro y cordial.

### HU-02. Respuestas con fuente (fase 1)

Como ciudadano, quiero saber de dónde sale la respuesta para poder confiar en ella.

- Cada respuesta muestra los documentos y secciones que usó.
- Si ningún documento es relevante, el asistente lo dice y sugiere un canal oficial, en lugar de inventar.
- El asistente nunca se presenta como el alcalde ni como un funcionario.

### HU-03. Cargar documentos (fase 1)

Como funcionario, quiero cargar documentos en PDF o Markdown para que el asistente responda con información actualizada.

- La ingesta divide cada documento en fragmentos, calcula sus embeddings y los guarda en la base vectorial.
- Volver a cargar un documento reemplaza su versión anterior.

### HU-04. Elegir el proveedor del modelo (fase 1)

Como administrador, quiero elegir el modelo de lenguaje sin cambiar código, para usar uno gratuito o uno de pago según el presupuesto.

- Proveedores gratuitos: Ollama (local), Groq y Google Gemini (plan gratuito).
- Proveedores de pago: Anthropic (Claude) y OpenAI.
- Se elige con la variable de entorno `LLM_PROVIDER`.

### HU-05. Consultar pico y placa (fase 2)

Como ciudadano, quiero preguntar "¿hoy tengo pico y placa?" y que el asistente lo calcule con el último dígito de mi placa y la fecha.

### HU-06. Estado de un trámite (fase 2)

Como ciudadano, quiero consultar el estado de mi solicitud con su número de radicado.

### HU-07. Panel de métricas (fase 3)

Como administrador, quiero ver las preguntas más frecuentes, los temas y las preguntas sin fuente para mejorar los documentos.

## Requisitos no funcionales

| Id | Requisito |
|---|---|
| RNF-01 | Ninguna clave ni contraseña escrita en el código: todo por variables de entorno |
| RNF-02 | Debe poder correr gratis de punta a punta (modelo y embeddings) |
| RNF-03 | El sistema se levanta con un solo comando (`docker compose up`) |
| RNF-04 | Pruebas automáticas que no necesitan internet ni claves |
| RNF-05 | Evaluación de la recuperación con un conjunto de preguntas fijas, ejecutada en CI |
| RNF-06 | Los documentos de ejemplo están marcados como no oficiales |
