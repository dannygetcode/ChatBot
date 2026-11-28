from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.chat import ChatService
from app.config import Settings
from app.llm.fake import FakeProvider
from app.main import crear_app
from app.rag.embeddings import HashEmbedder
from app.rag.ingest import ingerir_carpeta
from app.rag.store import InMemoryStore

CONOCIMIENTO = Path(__file__).parents[1] / "data" / "conocimiento"


@pytest.fixture
def llm() -> FakeProvider:
    return FakeProvider()


@pytest.fixture
def servicio(llm) -> ChatService:
    embedder, store = HashEmbedder(), InMemoryStore()
    ingerir_carpeta(CONOCIMIENTO, embedder, store)
    return ChatService(llm, embedder, store, top_k=4, min_score=0.2, max_historial=10)


@pytest.fixture
def cliente(servicio) -> TestClient:
    s = Settings(llm_provider="fake", embedding_backend="hash", admin_token="secreto", _env_file=None)
    with TestClient(crear_app(s, chat=servicio)) as c:
        yield c
