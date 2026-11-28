// Lectura de Server-Sent Events que llegan por partes desde fetch().

export type EventoSSE = { evento: string; datos: unknown };

/** Separa los eventos completos del texto acumulado y devuelve el resto incompleto. */
export function separarEventos(buffer: string): { eventos: EventoSSE[]; resto: string } {
  const bloques = buffer.replace(/\r\n/g, "\n").split("\n\n");
  const resto = bloques.pop() ?? "";
  const eventos: EventoSSE[] = [];
  for (const bloque of bloques) {
    let evento = "message";
    const lineasDatos: string[] = [];
    for (const linea of bloque.split("\n")) {
      if (linea.startsWith("event:")) evento = linea.slice(6).trim();
      else if (linea.startsWith("data:")) lineasDatos.push(linea.slice(5).trimStart());
    }
    if (lineasDatos.length) eventos.push({ evento, datos: JSON.parse(lineasDatos.join("\n")) });
  }
  return { eventos, resto };
}

export async function* leerEventos(cuerpo: ReadableStream<Uint8Array>): AsyncGenerator<EventoSSE> {
  const lector = cuerpo.getReader();
  const decodificador = new TextDecoder();
  let buffer = "";
  while (true) {
    const { value, done } = await lector.read();
    if (done) break;
    buffer += decodificador.decode(value, { stream: true });
    const { eventos, resto } = separarEventos(buffer);
    buffer = resto;
    yield* eventos;
  }
}
