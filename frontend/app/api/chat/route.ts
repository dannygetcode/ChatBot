// Backend for frontend: el navegador habla con Next.js y Next.js con la API de FastAPI.
// Así la URL del backend no se expone y no hace falta abrir CORS en producción.

const BACKEND_URL = process.env.BACKEND_URL ?? "http://localhost:8000";

export async function POST(request: Request) {
  const cuerpo = await request.text();
  let respuesta: Response;
  try {
    respuesta = await fetch(`${BACKEND_URL}/api/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: cuerpo,
      signal: request.signal,
    });
  } catch {
    return Response.json({ detalle: "El servicio del asistente no está disponible." }, { status: 503 });
  }
  if (!respuesta.ok || !respuesta.body) {
    return Response.json({ detalle: "No se pudo procesar la pregunta." }, { status: respuesta.status });
  }
  return new Response(respuesta.body, {
    headers: { "Content-Type": "text/event-stream", "Cache-Control": "no-cache, no-transform" },
  });
}
