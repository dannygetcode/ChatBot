"""Proveedores con API compatible con OpenAI: Ollama, Groq, Gemini y OpenAI."""

from collections.abc import AsyncIterator

import openai
from openai import AsyncOpenAI

from app.llm.base import LLMError, LLMProvider, Mensaje

URLS = {
    "groq": "https://api.groq.com/openai/v1",
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/",
}


class OpenAICompatibleProvider(LLMProvider):
    def __init__(self, nombre: str, modelo: str, api_key: str | None, base_url: str | None = None):
        self.nombre = nombre
        self.modelo = modelo
        # Ollama no pide clave, pero el cliente necesita un valor.
        self._cliente = AsyncOpenAI(api_key=api_key or "sin-clave", base_url=base_url)

    async def transmitir(self, sistema: str, mensajes: list[Mensaje]) -> AsyncIterator[str]:
        historial = [{"role": "system", "content": sistema}]
        historial += [{"role": m.rol, "content": m.contenido} for m in mensajes]
        try:
            flujo = await self._cliente.chat.completions.create(
                model=self.modelo, messages=historial, stream=True, temperature=0.2
            )
            async for parte in flujo:
                if parte.choices and parte.choices[0].delta.content:
                    yield parte.choices[0].delta.content
        except openai.AuthenticationError as e:
            raise LLMError(f"La clave de {self.nombre} no es válida.") from e
        except openai.RateLimitError as e:
            raise LLMError(f"Se alcanzó el límite de uso de {self.nombre}. Intenta en un momento.") from e
        except openai.APIConnectionError as e:
            raise LLMError(f"No hay conexión con {self.nombre}.") from e
        except openai.APIStatusError as e:
            raise LLMError(f"{self.nombre} respondió con un error ({e.status_code}).") from e
