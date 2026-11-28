# ADR 0003. RAG con pgvector y embeddings locales

- **Estado:** aceptada
- **Fecha:** 2026-11-28

## Contexto

En la hackathon, el texto completo del PDF se pegaba en cada pregunta después de quitarle tildes, palabras vacías y terminaciones (*stemming*). Eso tenía tres problemas: el texto llegaba deformado al modelo, los documentos largos superaban el límite de contexto y cada pregunta costaba más.

## Decisión

Recuperación aumentada con generación (RAG):

1. **Ingesta.** Cada documento se divide en fragmentos de unas 180 palabras con solapamiento, respetando los títulos de sección. El texto se guarda tal cual, sin *stemming*.
2. **Embeddings locales y gratuitos** con [FastEmbed](https://github.com/qdrant/fastembed) y el modelo multilingüe `paraphrase-multilingual-MiniLM-L12-v2` (384 dimensiones). Corre en CPU, sin GPU ni clave.
3. **Base vectorial PostgreSQL con pgvector**, con búsqueda por similitud de coseno. Para desarrollo y pruebas hay una implementación en memoria con la misma interfaz (`VectorStore`).
4. **Umbral de relevancia.** Si ningún fragmento supera el umbral, no se llama al modelo: el asistente responde que no tiene esa información y sugiere un canal oficial.

### Calibración del umbral

Se midió la similitud del mejor fragmento para las 16 preguntas válidas del conjunto de evaluación y para 6 preguntas fuera de tema:

| Grupo | Mínimo | Máximo |
|---|---|---|
| Preguntas válidas | 0,28 | 0,76 |
| Fuera de tema | 0,08 | 0,39 |

Los rangos se cruzan, así que ningún umbral separa todo. Con **0,25** todas las preguntas válidas encuentran su fuente (acierto@4 del 100 %, MRR 0,94) y el 83 % de las preguntas fuera de tema se descartan antes de llamar al modelo. Las que pasan el umbral quedan cubiertas por la instrucción de responder solo con las fuentes. Con 0,35, el valor inicial, se perdían 2 de las 16 preguntas válidas.

## Consecuencias

- Solo se envían al modelo los 4 fragmentos más relevantes, con su documento y sección, y eso permite citarlos.
- pgvector evita sumar otro servicio: la misma base puede guardar después las conversaciones y las métricas.
- La primera ingesta descarga el modelo de embeddings (unos 220 MB) y lo deja en caché.
