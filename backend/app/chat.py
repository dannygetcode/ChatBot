"""Servicio de chat: recupera fuentes, decide si responde y transmite la respuesta."""

from collections.abc import AsyncIterator
from dataclasses import dataclass

from app.llm.base import LLMError, LLMProvider, Mensaje
from app.rag.embeddings import Embedder
from app.rag.prompts import SIN_FUENTES, armar_sistema
from app.rag.store import Resultado, VectorStore, filtrar


@dataclass(frozen=True)
class Evento:
    """Un evento del flujo de respuesta: 'fuentes', 'texto', 'error' o 'fin'."""

    tipo: str
    datos: object


class ChatService:
    def __init__(
        self,
        llm: LLMProvider,
        embedder: Embedder,
        store: VectorStore,
        top_k: int,
        min_score: float,
        max_historial: int,
        relativo: float = 0.0,
    ):
        self.llm = llm
        self.embedder = embedder
        self.store = store
        self.top_k = top_k
        self.min_score = min_score
        self.max_historial = max_historial
        self.relativo = relativo

    def recuperar(self, pregunta: str) -> list[Resultado]:
        vector = self.embedder.embed([pregunta])[0]
        return filtrar(self.store.buscar(vector, self.top_k), self.min_score, self.relativo)

    async def responder(self, pregunta: str, historial: list[Mensaje]) -> AsyncIterator[Evento]:
        resultados = self.recuperar(pregunta)
        fuentes = [
            {
                "numero": i,
                "documento": r.fragmento.documento,
                "seccion": r.fragmento.seccion,
                "puntaje": round(r.puntaje, 3),
            }
            for i, r in enumerate(resultados, start=1)
        ]
        yield Evento("fuentes", fuentes)

        if not resultados:
            # Sin fuentes relevantes no se llama al modelo: así no puede inventar (ADR 0003).
            yield Evento("texto", SIN_FUENTES)
            yield Evento("fin", {"con_fuentes": False})
            return

        mensajes = historial[-self.max_historial :] + [Mensaje("user", pregunta)]
        try:
            async for texto in self.llm.transmitir(armar_sistema(resultados), mensajes):
                yield Evento("texto", texto)
        except LLMError as e:
            yield Evento("error", str(e))
        yield Evento("fin", {"con_fuentes": True})
