# Backend de MikhailAI

API en FastAPI que recupera fragmentos de documentos (RAG), arma el contexto con fuentes numeradas y transmite la respuesta del modelo elegido. Volver al [README principal](../README.md).

## Módulos

| Módulo | Responsabilidad |
|---|---|
| [`app/main.py`](app/main.py) | Rutas, CORS, arranque e indexación inicial |
| [`app/chat.py`](app/chat.py) | `ChatService`: recupera, filtra, decide si llamar al modelo y emite eventos |
| [`app/rag/chunking.py`](app/rag/chunking.py) | Fragmentación por secciones y líneas, con solape |
| [`app/rag/embeddings.py`](app/rag/embeddings.py) | `FastEmbedEmbedder` (real) y `HashEmbedder` (pruebas) |
| [`app/rag/store.py`](app/rag/store.py) | `InMemoryStore`, `PgVectorStore` y el filtro de relevancia |
| [`app/rag/ingest.py`](app/rag/ingest.py) | Lectura de PDF, Markdown y texto, e indexación |
| [`app/rag/prompts.py`](app/rag/prompts.py) | Instrucciones del asistente y armado de las fuentes |
| [`app/llm/`](app/llm/) | `LLMProvider` y sus implementaciones: compatible con OpenAI, Anthropic, extractivo y fake |
| [`app/config.py`](app/config.py) | Configuración por variables de entorno |

## API

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/api/salud` | Proveedor, modelo y número de fragmentos indexados |
| `POST` | `/api/chat` | `{ mensaje, historial }`. Responde con *Server-Sent Events* |
| `POST` | `/api/documentos` | Carga un archivo (`multipart`, campo `archivo`). Requiere el encabezado `X-Admin-Token` |

La documentación interactiva queda en `http://localhost:8000/docs`.

### Eventos de `/api/chat`

```text
event: fuentes   data: [{"numero": 1, "documento": "...", "seccion": "...", "puntaje": 0.53}]
event: texto     data: "parte de la respuesta"      (se repite)
event: error     data: "mensaje para el usuario"    (solo si falla el proveedor)
event: fin       data: {"con_fuentes": true}
```

## Variables de entorno

| Variable | Por defecto | Para qué |
|---|---|---|
| `LLM_PROVIDER` | `ollama` | `ollama`, `groq`, `gemini`, `openai`, `anthropic`, `extractivo` o `fake` |
| `LLM_MODEL` | según el proveedor | Cambia el modelo |
| `GROQ_API_KEY`, `GEMINI_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` | | Clave del proveedor elegido |
| `OLLAMA_BASE_URL` | `http://localhost:11434/v1` | Dirección de Ollama |
| `VECTOR_STORE` | `memory` | `memory` o `pgvector` |
| `DATABASE_URL` | `postgresql://mikhail:mikhail@localhost:5432/mikhail` | Conexión a PostgreSQL |
| `EMBEDDING_MODEL` | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | Modelo de FastEmbed |
| `TOP_K`, `MIN_SCORE`, `RELATIVE_SCORE` | `4`, `0.25`, `0.8` | Recuperación y filtros |
| `ADMIN_TOKEN` | sin definir | Habilita la carga de documentos |
| `CORS_ORIGINS` | `["http://localhost:3000"]` | Orígenes permitidos |

## Comandos

```bash
uv sync                                   # instala dependencias
uv run uvicorn app.main:app --reload      # API en el puerto 8000
uv run pytest                             # pruebas (sin red ni claves)
uv run ruff check . && uv run ruff format --check .
uv run python -m eval.evaluar             # evaluación de la recuperación
```

### Cargar un documento

```bash
curl -X POST http://localhost:8000/api/documentos \
  -H "X-Admin-Token: $ADMIN_TOKEN" \
  -F "archivo=@decreto-pico-y-placa.pdf"
```

## Evaluación

[`eval/preguntas.yaml`](eval/preguntas.yaml) tiene 16 preguntas con el documento que debería responderlas y 6 preguntas fuera de tema. [`eval/evaluar.py`](eval/evaluar.py) mide acierto@1, acierto@k, MRR y el porcentaje de preguntas fuera de tema que se descartan. Resultado actual: acierto@4 100 %, acierto@1 88 %, MRR 0,94 y rechazo del 83 %.
