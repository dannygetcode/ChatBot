"""Aplicación FastAPI de MikhailAI."""

import json
import logging
import secrets
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from app.chat import ChatService
from app.config import Settings, get_settings
from app.llm.base import Mensaje
from app.llm.factory import crear_proveedor
from app.rag.embeddings import Embedder, FastEmbedEmbedder, HashEmbedder
from app.rag.ingest import EXTENSIONES, ingerir, ingerir_carpeta
from app.rag.store import InMemoryStore, PgVectorStore, VectorStore
from app.schemas import ChatIn, DocumentoOut, SaludOut

log = logging.getLogger("mikhail")
MAX_ARCHIVO = 10 * 1024 * 1024  # 10 MB


def crear_embedder(s: Settings) -> Embedder:
    return HashEmbedder() if s.embedding_backend == "hash" else FastEmbedEmbedder(s.embedding_model)


def crear_store(s: Settings, dimension: int) -> VectorStore:
    return PgVectorStore(s.database_url, dimension) if s.vector_store == "pgvector" else InMemoryStore()


def crear_app(settings: Settings | None = None, chat: ChatService | None = None) -> FastAPI:
    s = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if chat is not None:
            app.state.chat = chat
        else:
            embedder = crear_embedder(s)
            store = crear_store(s, embedder.dimension)
            if store.contar() == 0 and Path(s.knowledge_dir).is_dir():
                indexados = ingerir_carpeta(s.knowledge_dir, embedder, store)
                log.info("Documentos indexados al arrancar: %s", indexados)
            app.state.chat = ChatService(
                crear_proveedor(s), embedder, store, s.top_k, s.min_score, s.max_history, s.relative_score
            )
        yield

    app = FastAPI(title="MikhailAI", version="1.0.0", lifespan=lifespan)
    app.add_middleware(CORSMiddleware, allow_origins=s.cors_origins, allow_methods=["GET", "POST"], allow_headers=["*"])

    def servicio(request: Request) -> ChatService:
        return request.app.state.chat

    Servicio = Annotated[ChatService, Depends(servicio)]

    @app.get("/api/salud", response_model=SaludOut)
    def salud(c: Servicio):
        return SaludOut(estado="ok", proveedor=c.llm.nombre, modelo=c.llm.modelo, fragmentos=c.store.contar())

    @app.post("/api/chat")
    async def chatear(entrada: ChatIn, c: Servicio):
        historial = [Mensaje(m.rol, m.contenido) for m in entrada.historial]

        async def eventos():
            async for ev in c.responder(entrada.mensaje.strip(), historial):
                yield f"event: {ev.tipo}\ndata: {json.dumps(ev.datos, ensure_ascii=False)}\n\n"

        return StreamingResponse(eventos(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"})

    @app.post("/api/documentos", response_model=DocumentoOut)
    async def cargar_documento(
        archivo: UploadFile,
        c: Servicio,
        x_admin_token: Annotated[str | None, Header()] = None,
    ):
        token_valido = bool(s.admin_token and x_admin_token) and secrets.compare_digest(x_admin_token, s.admin_token)
        if not token_valido:
            raise HTTPException(403, "Se requiere el token de administrador")
        nombre = Path(archivo.filename or "").name
        if Path(nombre).suffix.lower() not in EXTENSIONES:
            raise HTTPException(415, "Formato no soportado. Usa PDF, Markdown o texto.")
        contenido = await archivo.read(MAX_ARCHIVO + 1)
        if len(contenido) > MAX_ARCHIVO:
            raise HTTPException(413, "El archivo supera los 10 MB")
        return DocumentoOut(documento=nombre, fragmentos=ingerir(nombre, contenido, c.embedder, c.store))

    return app


app = crear_app()
