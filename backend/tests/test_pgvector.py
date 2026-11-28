"""Prueba de integración con PostgreSQL + pgvector real.

Solo corre si existe TEST_DATABASE_URL (en CI se levanta un contenedor pgvector).
"""

import os

import pytest

from app.rag.chunking import Fragmento
from app.rag.embeddings import HashEmbedder

URL = os.environ.get("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not URL, reason="Sin TEST_DATABASE_URL")


def test_pgvector_guarda_busca_y_reemplaza():
    from app.rag.store import PgVectorStore

    emb = HashEmbedder(dimension=256)
    store = PgVectorStore(URL, emb.dimension)
    store._conn.execute("TRUNCATE fragmentos")

    a = [Fragmento("a.md", "Predial", "pago del impuesto predial", 0)]
    b = [Fragmento("b.md", "Buses", "horario del transporte público", 0)]
    store.reemplazar_documento("a.md", a, emb.embed([a[0].texto]))
    store.reemplazar_documento("b.md", b, emb.embed([b[0].texto]))
    assert store.contar() == 2

    mejor = store.buscar(emb.embed(["impuesto predial"])[0], k=1)[0]
    assert mejor.fragmento.documento == "a.md" and 0 < mejor.puntaje <= 1

    store.reemplazar_documento("a.md", a + [Fragmento("a.md", "Predial", "descuentos", 1)], emb.embed(["x", "y"]))
    assert store.contar() == 3
