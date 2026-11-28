# MikhailAI, asistente ciudadano con RAG

Asistente virtual para que la ciudadanía resuelva dudas sobre trámites, impuestos, movilidad y eventos de su municipio. Responde **solo con los documentos que carga la alcaldía**, muestra de qué documento y sección sacó cada respuesta, y cuando no tiene la información lo dice en lugar de inventar.

Nació en una hackathon en 2024 como un prototipo en Streamlit. Esta versión lo reconstruye como un producto: arquitectura por capas, RAG con base vectorial, proveedores de modelo intercambiables (gratuitos y de pago), pruebas, evaluación automática y CI.

[![CI](https://github.com/dannygetcode/ChatBot/actions/workflows/ci.yml/badge.svg)](https://github.com/dannygetcode/ChatBot/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs&logoColor=white)
![React](https://img.shields.io/badge/React-19-149ECA?logo=react&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-pgvector-336791?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

> Los documentos incluidos son **ejemplos para la demo**, no información oficial de ninguna alcaldía.

## Capturas

| Respuesta con fuentes | Sin información, no inventa |
|---|---|
| ![Respuesta con tabla y fuentes numeradas](docs/capturas/02-respuesta-con-fuentes.png) | ![Pregunta fuera de tema sin fuentes](docs/capturas/03-sin-fuentes.png) |

| Inicio con preguntas sugeridas | En el celular |
|---|---|
| ![Pantalla de inicio](docs/capturas/01-inicio.png) | ![Vista en celular](docs/capturas/04-movil.png) |

Capturas tomadas con el proveedor `extractivo`, que funciona sin ningún modelo de lenguaje. Con Ollama, Groq, Gemini, OpenAI o Claude, la respuesta se redacta en lenguaje natural con las mismas fuentes.

## Contenido

1. [Qué hace](#qué-hace)
2. [Arquitectura](#arquitectura)
3. [Cómo responde una pregunta](#cómo-responde-una-pregunta)
4. [Cómo se cargan los documentos](#cómo-se-cargan-los-documentos)
5. [Proveedores de modelo: gratis o de pago](#proveedores-de-modelo-gratis-o-de-pago)
6. [Calidad: pruebas y evaluación](#calidad-pruebas-y-evaluación)
7. [Cómo ejecutarlo](#cómo-ejecutarlo)
8. [Estructura del repositorio](#estructura-del-repositorio)
9. [Documentación de ingeniería](#documentación-de-ingeniería)
10. [Historia: de la hackathon a esta versión](#historia-de-la-hackathon-a-esta-versión)
11. [Limitaciones conocidas](#limitaciones-conocidas)

## Qué hace

- **Responde en lenguaje natural** y transmite la respuesta mientras se genera.
- **Cita sus fuentes**: cada respuesta lista los documentos y secciones que usó, numerados como en el texto.
- **No inventa**: si ninguna fuente es relevante, no llama al modelo y sugiere un canal oficial.
- **Recuerda la conversación**: usa los últimos 10 mensajes como contexto.
- **Funciona gratis de punta a punta**: embeddings locales y modelos gratuitos (o ningún modelo, con el modo `extractivo`).
- **Carga documentos** en PDF, Markdown o texto, desde una carpeta o por la API con un token de administrador.

## Arquitectura

El navegador solo habla con Next.js. Sus *route handlers* actúan como *backend for frontend* y reenvían la conversación a la API de FastAPI, así la dirección del backend no se expone. En el backend, `ChatService` coordina tres piezas intercambiables: el `Embedder` (FastEmbed, local), la `VectorStore` (en memoria para desarrollo o PostgreSQL con pgvector) y el `LLMProvider`, que se elige con una variable de entorno.

![Arquitectura de MikhailAI](docs/diagramas/01-arquitectura.svg)

| Parte | Tecnología |
|---|---|
| [Frontend](frontend/) | Next.js 16, React 19, Tailwind CSS 4, react-markdown |
| [Backend](backend/) | Python 3.12, FastAPI, Pydantic, uv |
| Recuperación | FastEmbed (`paraphrase-multilingual-MiniLM-L12-v2`), pgvector |
| Modelos | Ollama, Groq, Gemini, OpenAI, Anthropic (Claude) |
| Infraestructura | Docker Compose, GitHub Actions |

## Cómo responde una pregunta

1. El backend convierte la pregunta en un vector y busca los 4 fragmentos más parecidos.
2. **Filtra** los que no superan una similitud de 0,25 y los que quedan muy lejos del mejor resultado (menos del 80 % de su puntaje). Los dos valores se calibraron con datos ([ADR 0003](docs/adr/0003-rag-pgvector-embeddings-locales.md)).
3. Envía al navegador las fuentes primero y luego la respuesta por partes, como *Server-Sent Events*.
4. Si ninguna fuente pasa el filtro, responde que no tiene esa información **sin llamar al modelo**.

![Secuencia de una pregunta](docs/diagramas/02-secuencia-pregunta.svg)

El modelo recibe instrucciones de responder solo con las fuentes, citarlas con su número, no presentarse como el alcalde ni como un funcionario y no pedir datos personales sensibles ([`prompts.py`](backend/app/rag/prompts.py)).

## Cómo se cargan los documentos

Al arrancar, el backend indexa la carpeta `backend/data/conocimiento`. Cada documento se divide en fragmentos que respetan los títulos de sección y no cortan líneas, así las tablas y listas llegan completas al modelo. Volver a cargar un documento reemplaza su versión anterior.

![Ingesta de documentos](docs/diagramas/03-ingesta.svg)

## Proveedores de modelo: gratis o de pago

Se elige con `LLM_PROVIDER` y, si se quiere, `LLM_MODEL`. No hay que tocar código ([ADR 0002](docs/adr/0002-proveedor-llm-intercambiable.md)).

| `LLM_PROVIDER` | Costo | Qué necesitas | Modelo por defecto |
|---|---|---|---|
| `extractivo` | Gratis | Nada | Ninguno: cita el fragmento más relevante |
| `ollama` | Gratis | [Ollama](https://ollama.com) instalado y `ollama pull llama3.2` | `llama3.2` |
| `groq` | Gratis (con límites) | `GROQ_API_KEY` de [console.groq.com](https://console.groq.com) | `llama-3.3-70b-versatile` |
| `gemini` | Gratis (con límites) | `GEMINI_API_KEY` de [Google AI Studio](https://aistudio.google.com/apikey) | `gemini-2.5-flash` |
| `openai` | De pago | `OPENAI_API_KEY` | `gpt-4.1-mini` |
| `anthropic` | De pago | `ANTHROPIC_API_KEY` | `claude-opus-5-5` |

Con Claude, las peticiones activan el respaldo automático del servidor: si el modelo declina una solicitud, la API la reintenta con otro modelo dentro de la misma llamada.

## Calidad: pruebas y evaluación

| Qué | Cómo | Resultado |
|---|---|---|
| Pruebas del backend | `pytest`: fragmentación, base vectorial, filtros, servicio de chat, API, proveedores | 27 pruebas, sin red ni claves |
| Integración con pgvector | Prueba contra PostgreSQL real (contenedor en CI) | Corre en CI |
| Pruebas del frontend | `vitest`: lectura de eventos SSE | 2 pruebas |
| Evaluación de la recuperación | 16 preguntas con su documento esperado y 6 preguntas fuera de tema, con el modelo de embeddings real | **acierto@4 100 %**, acierto@1 88 %, MRR 0,94, rechazo fuera de tema 83 % |
| Estilo | `ruff` (Python) y ESLint (TypeScript) | Sin errores |

La [CI](.github/workflows/ci.yml) corre todo en cada *push* y falla si el acierto@4 de la evaluación baja del 85 %. También construye las imágenes de Docker.

## Cómo ejecutarlo

### Con Docker (todo junto)

```bash
cp .env.example .env          # elige el proveedor; por defecto, extractivo
docker compose up --build
```

Abre `http://localhost:3000`. La primera construcción descarga el modelo de embeddings (unos 220 MB).

### Sin Docker (desarrollo)

Requisitos: Python 3.12 con [uv](https://docs.astral.sh/uv/) y Node.js 20.9 o superior.

```bash
# Terminal 1: API en http://localhost:8000 (documentación en /docs)
cd backend
uv sync
LLM_PROVIDER=extractivo uv run uvicorn app.main:app --reload

# Terminal 2: interfaz en http://localhost:3000
cd frontend
npm install
npm run dev
```

En Windows (PowerShell), la variable se define con `$env:LLM_PROVIDER="extractivo"` antes de `uv run`.

## Estructura del repositorio

```
ChatBot/
├── backend/            API FastAPI, RAG, proveedores, pruebas y evaluación
├── frontend/           Interfaz de chat en Next.js
├── docs/
│   ├── requisitos.md   Historias de usuario y requisitos no funcionales
│   ├── adr/            Decisiones de arquitectura
│   ├── roadmap.md      Fases del proyecto
│   ├── diagramas/      Diagramas de este README
│   └── capturas/       Capturas de la interfaz
├── docker-compose.yml
└── .github/workflows/  CI
```

## Documentación de ingeniería

| Documento | Contenido |
|---|---|
| [Requisitos](docs/requisitos.md) | Actores, historias de usuario con criterios de aceptación y requisitos no funcionales |
| [ADR 0001](docs/adr/0001-stack-fastapi-nextjs.md) | Por qué FastAPI y Next.js |
| [ADR 0002](docs/adr/0002-proveedor-llm-intercambiable.md) | Proveedor de modelo intercambiable y gratuito por defecto |
| [ADR 0003](docs/adr/0003-rag-pgvector-embeddings-locales.md) | RAG con pgvector, embeddings locales y calibración del umbral |
| [Hoja de ruta](docs/roadmap.md) | Fases 2 a 4: herramientas (pico y placa, estado de trámites), panel de métricas, producción |
| [Backend](backend/README.md) y [frontend](frontend/README.md) | Detalle de cada parte |

## Historia: de la hackathon a esta versión

La primera versión se presentó en una hackathon en 2024. Está guardada en la etiqueta [`v0-hackathon`](https://github.com/dannygetcode/ChatBot/tree/v0-hackathon).

https://github.com/user-attachments/assets/3e21e981-1a39-498c-95ef-a5e8b9e26d8e

| | Hackathon (2024) | Versión 1 (2026) |
|---|---|---|
| Arquitectura | Una app de Streamlit con todo en un archivo | Backend FastAPI y frontend Next.js por capas |
| Modelo | OpenAI de pago, con una API que ya no existe | Seis proveedores, gratis por defecto |
| Documentos | Todo el PDF en cada pregunta, con *stemming* que deformaba el texto | RAG: solo los fragmentos relevantes, con el texto original |
| Fuentes | No se mostraban | Cada respuesta cita documento y sección |
| Sin información | El modelo respondía igual | No se llama al modelo y se sugiere un canal oficial |
| Identidad | Se presentaba como el alcalde | Asistente virtual, sin suplantar a nadie |
| Seguridad | Clave y usuario `admin/123` en el código | Variables de entorno y token para cargar documentos |
| Calidad | Sin pruebas | Pruebas, evaluación con métricas y CI |

## Limitaciones conocidas

- Los documentos son de ejemplo. Para un uso real habría que cargar los documentos oficiales y revisar el umbral con preguntas reales.
- El modelo de embeddings es pequeño y a veces mezcla temas cercanos. Por ejemplo, para "¿qué día no puedo circular?" también trae el horario de atención. La búsqueda híbrida y el reordenamiento están en la hoja de ruta.
- La carga de documentos se hace por API con un token; todavía no hay panel de administración (fase 3).
- No guarda conversaciones ni métricas de uso (fase 3).
