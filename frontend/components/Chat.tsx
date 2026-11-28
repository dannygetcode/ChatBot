"use client";

import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { leerEventos } from "@/lib/sse";
import type { Fuente, Mensaje, Salud } from "@/lib/tipos";

const SUGERENCIAS = [
  { titulo: "Pico y placa", pregunta: "Mi placa termina en 7, ¿qué día no puedo circular?" },
  { titulo: "Impuesto predial", pregunta: "¿Hay descuento si pago el predial a tiempo?" },
  { titulo: "Certificado de residencia", pregunta: "¿Qué necesito para sacar el certificado de residencia?" },
  { titulo: "PQRS", pregunta: "¿Cuántos días tienen para responder una petición?" },
];

const nuevoId = () => Math.random().toString(36).slice(2);

export default function Chat() {
  const [mensajes, setMensajes] = useState<Mensaje[]>([]);
  const [texto, setTexto] = useState("");
  const [ocupado, setOcupado] = useState(false);
  const [salud, setSalud] = useState<Salud | null>(null);
  const finRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    fetch("/api/salud")
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => d?.disponible && setSalud(d))
      .catch(() => setSalud(null));
  }, []);

  useEffect(() => {
    finRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [mensajes]);

  const actualizar = (id: string, cambio: (m: Mensaje) => Mensaje) =>
    setMensajes((lista) => lista.map((m) => (m.id === id ? cambio(m) : m)));

  async function enviar(pregunta: string) {
    const limpia = pregunta.trim();
    if (!limpia || ocupado) return;
    const historial = mensajes
      .filter((m) => !m.error && m.contenido)
      .map(({ rol, contenido }) => ({ rol, contenido }));
    const idRespuesta = nuevoId();
    setMensajes((lista) => [
      ...lista,
      { id: nuevoId(), rol: "user", contenido: limpia },
      { id: idRespuesta, rol: "assistant", contenido: "", pendiente: true },
    ]);
    setTexto("");
    setOcupado(true);

    try {
      const respuesta = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mensaje: limpia, historial }),
      });
      if (!respuesta.ok || !respuesta.body) throw new Error("El asistente no está disponible en este momento.");

      for await (const { evento, datos } of leerEventos(respuesta.body)) {
        if (evento === "fuentes") actualizar(idRespuesta, (m) => ({ ...m, fuentes: datos as Fuente[] }));
        else if (evento === "texto")
          actualizar(idRespuesta, (m) => ({ ...m, contenido: m.contenido + (datos as string), pendiente: false }));
        else if (evento === "error") actualizar(idRespuesta, (m) => ({ ...m, error: datos as string }));
      }
    } catch (e) {
      actualizar(idRespuesta, (m) => ({ ...m, error: e instanceof Error ? e.message : "Ocurrió un error." }));
    } finally {
      actualizar(idRespuesta, (m) => ({ ...m, pendiente: false }));
      setOcupado(false);
    }
  }

  return (
    <div className="flex h-dvh flex-col bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-3xl items-center gap-3 px-4 py-3">
          <div className="grid size-10 place-items-center rounded-xl bg-marino text-lg font-bold text-white" aria-hidden>
            M
          </div>
          <div className="min-w-0 flex-1">
            <h1 className="text-base font-semibold text-slate-900">MikhailAI</h1>
            <p className="truncate text-xs text-slate-500">Asistente virtual para trámites y servicios municipales</p>
          </div>
          <span
            className="rounded-full border border-slate-200 px-2.5 py-1 text-xs text-slate-600"
            title={salud ? `${salud.fragmentos} fragmentos indexados` : "Backend no disponible"}
          >
            <span className={`mr-1.5 inline-block size-2 rounded-full ${salud ? "bg-emerald-500" : "bg-slate-300"}`} />
            {salud ? `${salud.proveedor} · ${salud.modelo}` : "sin conexión"}
          </span>
        </div>
        <p className="bg-amber-50 px-4 py-1.5 text-center text-xs text-amber-800">
          Demo: responde con documentos de ejemplo, no con información oficial.
        </p>
      </header>

      <main className="flex-1 overflow-y-auto">
        <div className="mx-auto max-w-3xl space-y-6 px-4 py-6">
          {mensajes.length === 0 && <Bienvenida onElegir={enviar} />}
          {mensajes.map((m) => (m.rol === "user" ? <Pregunta key={m.id} m={m} /> : <Respuesta key={m.id} m={m} />))}
          <div ref={finRef} />
        </div>
      </main>

      <form
        className="border-t border-slate-200 bg-white"
        onSubmit={(e) => {
          e.preventDefault();
          enviar(texto);
        }}
      >
        <div className="mx-auto flex max-w-3xl items-end gap-2 px-4 py-3">
          <label htmlFor="pregunta" className="sr-only">
            Escribe tu pregunta
          </label>
          <textarea
            id="pregunta"
            rows={1}
            maxLength={2000}
            value={texto}
            onChange={(e) => setTexto(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                enviar(texto);
              }
            }}
            placeholder="Escribe tu pregunta…"
            className="max-h-40 min-h-11 flex-1 resize-none rounded-xl border border-slate-300 px-4 py-2.5 text-sm outline-none focus:border-marino focus:ring-2 focus:ring-marino/20"
          />
          <button
            type="submit"
            disabled={ocupado || !texto.trim()}
            className="h-11 rounded-xl bg-marino px-5 text-sm font-medium text-white transition hover:bg-marino-oscuro disabled:cursor-not-allowed disabled:opacity-40"
          >
            {ocupado ? "Respondiendo…" : "Enviar"}
          </button>
        </div>
      </form>
    </div>
  );
}

function Bienvenida({ onElegir }: { onElegir: (pregunta: string) => void }) {
  return (
    <section className="pt-6 text-center">
      <h2 className="text-2xl font-semibold text-slate-900">¿En qué te puedo ayudar?</h2>
      <p className="mx-auto mt-2 max-w-md text-sm text-slate-600">
        Pregunta por trámites, impuestos, movilidad o eventos. Cada respuesta muestra el documento del que salió.
      </p>
      <div className="mt-8 grid gap-3 text-left sm:grid-cols-2">
        {SUGERENCIAS.map((s) => (
          <button
            key={s.titulo}
            onClick={() => onElegir(s.pregunta)}
            className="rounded-xl border border-slate-200 bg-white p-4 transition hover:border-marino/40 hover:shadow-sm"
          >
            <span className="text-xs font-semibold uppercase tracking-wide text-marino">{s.titulo}</span>
            <span className="mt-1 block text-sm text-slate-700">{s.pregunta}</span>
          </button>
        ))}
      </div>
    </section>
  );
}

function Pregunta({ m }: { m: Mensaje }) {
  return (
    <div className="flex justify-end">
      <p className="max-w-[85%] whitespace-pre-wrap rounded-2xl rounded-br-sm bg-marino px-4 py-2.5 text-sm text-white">
        {m.contenido}
      </p>
    </div>
  );
}

function Respuesta({ m }: { m: Mensaje }) {
  return (
    <article className="max-w-[90%] rounded-2xl rounded-bl-sm border border-slate-200 bg-white px-4 py-3 shadow-sm">
      {m.pendiente && !m.contenido ? (
        <p className="flex items-center gap-1 text-sm text-slate-500" aria-live="polite">
          Buscando en los documentos
          <span className="animate-pulse">…</span>
        </p>
      ) : (
        <div className="respuesta text-sm leading-relaxed text-slate-800">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{m.contenido}</ReactMarkdown>
        </div>
      )}
      {m.error && <p className="mt-2 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{m.error}</p>}
      {!!m.fuentes?.length && (
        <footer className="mt-3 border-t border-slate-100 pt-2">
          <p className="mb-1.5 text-xs font-medium text-slate-500">Fuentes</p>
          <ul className="flex flex-wrap gap-1.5">
            {m.fuentes.map((f) => (
              <li
                key={f.numero}
                className="rounded-md bg-slate-100 px-2 py-1 text-xs text-slate-700"
                title={`Similitud ${f.puntaje}`}
              >
                <span className="font-semibold text-marino">[{f.numero}]</span> {f.documento.replace(/\.(md|pdf|txt)$/, "")}
                <span className="text-slate-400"> · {f.seccion}</span>
              </li>
            ))}
          </ul>
        </footer>
      )}
    </article>
  );
}
