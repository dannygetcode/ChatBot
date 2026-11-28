"""Ingesta: lee documentos (Markdown, texto o PDF), los fragmenta y guarda sus embeddings."""

from io import BytesIO
from pathlib import Path

from pypdf import PdfReader

from app.rag.chunking import fragmentar
from app.rag.embeddings import Embedder
from app.rag.store import VectorStore

EXTENSIONES = {".md", ".txt", ".pdf"}


def extraer_texto(nombre: str, contenido: bytes) -> str:
    if nombre.lower().endswith(".pdf"):
        paginas = PdfReader(BytesIO(contenido)).pages
        return "\n\n".join(p.extract_text() or "" for p in paginas)
    return contenido.decode("utf-8")


def ingerir(nombre: str, contenido: bytes, embedder: Embedder, store: VectorStore) -> int:
    """Indexa un documento y devuelve cuántos fragmentos generó. Reemplaza versiones anteriores."""
    fragmentos = fragmentar(nombre, extraer_texto(nombre, contenido))
    if not fragmentos:
        return 0
    vectores = embedder.embed([f"{f.seccion}. {f.texto}" for f in fragmentos])
    store.reemplazar_documento(nombre, fragmentos, vectores)
    return len(fragmentos)


def ingerir_carpeta(carpeta: str | Path, embedder: Embedder, store: VectorStore) -> dict[str, int]:
    resultado = {}
    for ruta in sorted(Path(carpeta).iterdir()):
        if ruta.suffix.lower() in EXTENSIONES:
            resultado[ruta.name] = ingerir(ruta.name, ruta.read_bytes(), embedder, store)
    return resultado
