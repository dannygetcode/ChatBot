"""Crea el proveedor configurado en LLM_PROVIDER."""

from app.config import Settings
from app.llm.anthropic_provider import AnthropicProvider
from app.llm.base import LLMProvider
from app.llm.extractivo import ExtractivoProvider
from app.llm.fake import FakeProvider
from app.llm.openai_compatible import URLS, OpenAICompatibleProvider


def crear_proveedor(s: Settings) -> LLMProvider:
    match s.llm_provider:
        case "ollama":
            return OpenAICompatibleProvider("ollama", s.modelo, None, s.ollama_base_url)
        case "groq":
            clave = _requerida(s.groq_api_key, "GROQ_API_KEY")
            return OpenAICompatibleProvider("groq", s.modelo, clave, URLS["groq"])
        case "gemini":
            clave = _requerida(s.gemini_api_key, "GEMINI_API_KEY")
            return OpenAICompatibleProvider("gemini", s.modelo, clave, URLS["gemini"])
        case "openai":
            return OpenAICompatibleProvider("openai", s.modelo, _requerida(s.openai_api_key, "OPENAI_API_KEY"))
        case "anthropic":
            return AnthropicProvider(s.modelo, s.anthropic_api_key)
        case "extractivo":
            return ExtractivoProvider()
        case "fake":
            return FakeProvider()
    raise ValueError(f"Proveedor desconocido: {s.llm_provider}")


def _requerida(valor: str | None, variable: str) -> str:
    if not valor:
        raise ValueError(f"Falta la variable de entorno {variable} para este proveedor.")
    return valor
