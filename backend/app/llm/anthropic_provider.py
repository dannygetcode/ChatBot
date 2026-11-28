"""Proveedor de Claude con el SDK oficial de Anthropic (opción de pago)."""

from collections.abc import AsyncIterator

import anthropic

from app.llm.base import LLMError, LLMProvider, Mensaje


class AnthropicProvider(LLMProvider):
    nombre = "anthropic"

    def __init__(self, modelo: str, api_key: str | None = None):
        self.modelo = modelo
        # Sin clave explícita, el SDK la busca en ANTHROPIC_API_KEY o en el perfil de `ant auth login`.
        self._cliente = anthropic.AsyncAnthropic(api_key=api_key) if api_key else anthropic.AsyncAnthropic()

    async def transmitir(self, sistema: str, mensajes: list[Mensaje]) -> AsyncIterator[str]:
        historial = [{"role": m.rol, "content": m.contenido} for m in mensajes]
        try:
            # fallbacks="default": si el modelo declina la petición, la API la reintenta
            # con un modelo de respaldo dentro de la misma llamada.
            async with self._cliente.beta.messages.stream(
                model=self.modelo,
                max_tokens=16000,
                system=sistema,
                messages=historial,
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
            ) as flujo:
                async for texto in flujo.text_stream:
                    yield texto
                final = await flujo.get_final_message()
            if final.stop_reason == "refusal":
                yield "\n\nNo puedo ayudarte con esa solicitud."
        except anthropic.AuthenticationError as e:
            raise LLMError("La clave de Anthropic no es válida.") from e
        except anthropic.RateLimitError as e:
            raise LLMError("Se alcanzó el límite de uso de Anthropic. Intenta en un momento.") from e
        except anthropic.APIStatusError as e:
            raise LLMError(f"Anthropic respondió con un error ({e.status_code}).") from e
        except anthropic.APIConnectionError as e:
            raise LLMError("No hay conexión con Anthropic.") from e
