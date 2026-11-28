const BACKEND_URL = process.env.BACKEND_URL ?? "http://localhost:8000";

export async function GET() {
  try {
    const respuesta = await fetch(`${BACKEND_URL}/api/salud`, { cache: "no-store" });
    if (!respuesta.ok) return Response.json({ disponible: false }, { status: 503 });
    return Response.json({ disponible: true, ...(await respuesta.json()) });
  } catch {
    return Response.json({ disponible: false }, { status: 503 });
  }
}
