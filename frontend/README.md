# Frontend de MikhailAI

Interfaz de chat en Next.js 16 y React 19. Muestra la respuesta mientras se genera, las fuentes numeradas de cada respuesta y preguntas sugeridas para empezar. Volver al [README principal](../README.md).

## Capturas

| Inicio | Respuesta con tabla y fuentes |
|---|---|
| ![Pantalla de inicio con preguntas sugeridas](../docs/capturas/01-inicio.png) | ![Respuesta con tabla de pico y placa y fuentes](../docs/capturas/02-respuesta-con-fuentes.png) |

| Pregunta fuera de tema | Celular |
|---|---|
| ![El asistente dice que no tiene la información](../docs/capturas/03-sin-fuentes.png) | ![Vista en un celular](../docs/capturas/04-movil.png) |

## Cómo funciona

- **Backend for frontend.** El navegador solo llama a `/api/chat` y `/api/salud` de Next.js. Esos [route handlers](app/api/) reenvían la petición al backend con la variable `BACKEND_URL`, así la dirección del backend nunca llega al navegador.
- **Streaming.** [`lib/sse.ts`](lib/sse.ts) lee los *Server-Sent Events* de la respuesta por partes y [`components/Chat.tsx`](components/Chat.tsx) va pintando el texto a medida que llega.
- **Fuentes.** Las fuentes llegan antes que el texto y se muestran al pie de cada respuesta con su número, documento y sección.
- **Markdown.** Las respuestas se muestran con `react-markdown` y `remark-gfm`, que da formato a listas y tablas.
- **Estado del servicio.** El encabezado muestra el proveedor y el modelo en uso, o "sin conexión" si el backend no responde.
- **Accesibilidad.** Etiquetas para lectores de pantalla, aviso de "buscando" con `aria-live`, `Enter` para enviar y `Shift + Enter` para un salto de línea.

## Comandos

```bash
npm install
npm run dev       # http://localhost:3000 (necesita el backend en el puerto 8000)
npm test          # pruebas con vitest
npm run lint
npm run build     # build de producción (salida standalone para Docker)
```

| Variable | Por defecto | Para qué |
|---|---|---|
| `BACKEND_URL` | `http://localhost:8000` | Dirección de la API de FastAPI, usada solo en el servidor |

## Estructura

```
app/
├── page.tsx              Página principal
├── layout.tsx            Metadatos, idioma y fuentes
├── globals.css           Tema (azul institucional) y estilos del Markdown
└── api/
    ├── chat/route.ts     Proxy con streaming hacia el backend
    └── salud/route.ts    Estado del backend
components/Chat.tsx       Chat, sugerencias, respuestas y fuentes
lib/sse.ts                Lectura de Server-Sent Events (con pruebas)
lib/tipos.ts              Tipos compartidos
```
