# ADR 0002. Proveedor de modelo intercambiable, gratuito por defecto

- **Estado:** aceptada
- **Fecha:** 2026-11-28

## Contexto

En la hackathon el bot dependía de una clave de pago de OpenAI escrita en el código. Además usaba `openai.ChatCompletion`, una API que la librería ya no ofrece. Queremos que cualquiera pueda correr el proyecto gratis y que una alcaldía pueda pasar a un modelo de pago sin reescribir nada.

## Decisión

Una interfaz propia, `LLMProvider`, con un solo método: transmitir una respuesta a partir de una lista de mensajes. Cada proveedor la implementa y se elige con `LLM_PROVIDER`.

| Proveedor | Costo | Implementación |
|---|---|---|
| `ollama` | Gratis, corre en el equipo | API compatible con OpenAI |
| `groq` | Plan gratuito en la nube | API compatible con OpenAI |
| `gemini` | Plan gratuito en la nube | API compatible con OpenAI |
| `openai` | De pago | SDK de OpenAI |
| `anthropic` | De pago | SDK de Anthropic, modelo `claude-opus-5-5` con respaldo automático del servidor si el modelo declina |
| `extractivo` | Gratis, sin red ni modelo | Responde citando el fragmento más relevante |
| `fake` | Gratis, sin red | Respuestas fijas para pruebas |

Los tres gratuitos y OpenAI comparten una sola clase (`OpenAICompatibleProvider`) que solo cambia la URL base, el modelo y la clave.

`extractivo` no genera texto: devuelve el fragmento con mayor similitud y su cita. Sirve para probar el proyecto sin instalar nada ni pedir claves, y como respaldo si no hay ningún proveedor disponible.

## Consecuencias

- Cambiar de modelo es cambiar dos variables de entorno.
- Las pruebas usan `fake` y no necesitan internet ni claves.
- Funciones exclusivas de un proveedor quedan fuera de la interfaz común, salvo que se agreguen a todos.
