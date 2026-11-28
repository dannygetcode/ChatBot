import { describe, expect, it } from "vitest";
import { separarEventos } from "./sse";

describe("separarEventos", () => {
  it("lee eventos completos y guarda el resto", () => {
    const buffer = 'event: fuentes\ndata: []\n\nevent: texto\ndata: "Hola"\n\nevent: tex';
    const { eventos, resto } = separarEventos(buffer);
    expect(eventos).toEqual([
      { evento: "fuentes", datos: [] },
      { evento: "texto", datos: "Hola" },
    ]);
    expect(resto).toBe("event: tex");
  });

  it("acepta saltos de línea de Windows", () => {
    const { eventos } = separarEventos('event: fin\r\ndata: {"con_fuentes":true}\r\n\r\n');
    expect(eventos).toEqual([{ evento: "fin", datos: { con_fuentes: true } }]);
  });
});
