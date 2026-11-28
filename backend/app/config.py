"""Configuración leída de variables de entorno (o de un archivo .env)."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

Provider = Literal["ollama", "groq", "gemini", "openai", "anthropic", "extractivo", "fake"]

# Modelo por defecto de cada proveedor. Se puede cambiar con LLM_MODEL.
MODELOS_POR_DEFECTO: dict[str, str] = {
    "ollama": "llama3.2",
    "groq": "llama-3.3-70b-versatile",
    "gemini": "gemini-2.5-flash",
    "openai": "gpt-4.1-mini",
    "anthropic": "claude-opus-5-5",
    "extractivo": "sin modelo",
    "fake": "fake",
}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Modelo de lenguaje
    llm_provider: Provider = "ollama"
    llm_model: str | None = None
    ollama_base_url: str = "http://localhost:11434/v1"
    groq_api_key: str | None = None
    gemini_api_key: str | None = None
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None

    # Recuperación (RAG)
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    embedding_backend: Literal["fastembed", "hash"] = "fastembed"
    vector_store: Literal["memory", "pgvector"] = "memory"
    database_url: str = "postgresql://mikhail:mikhail@localhost:5432/mikhail"
    knowledge_dir: str = "data/conocimiento"
    top_k: int = 4
    min_score: float = 0.25
    relative_score: float = 0.8  # descarta fuentes con menos del 80 % del mejor puntaje

    # API
    cors_origins: list[str] = ["http://localhost:3000"]
    admin_token: str | None = None  # habilita POST /api/documentos
    max_history: int = 10

    @property
    def modelo(self) -> str:
        return self.llm_model or MODELOS_POR_DEFECTO[self.llm_provider]


@lru_cache
def get_settings() -> Settings:
    return Settings()
