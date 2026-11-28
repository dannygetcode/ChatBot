"""Proveedor sin red para pruebas: arma una respuesta a partir del contexto recibido."""

from collections.abc import AsyncIterator

from app.llm.base import LLMProvider, Mensaje


class FakeProvider(LLMProvider):
    nombre = "fake"
    modelo = "fake"

    def __init__(self) -> None:
        self.ultimo_sistema: str | None = None
        self.ultimos_mensajes: list[Mensaje] = []

    async def transmitir(self, sistema: str, mensajes: list[Mensaje]) -> AsyncIterator[str]:
        self.ultimo_sistema = sistema
        self.ultimos_mensajes = list(mensajes)
        respuesta = f"Según la información disponible: {mensajes[-1].contenido}"
        for palabra in respuesta.split(" "):
            yield palabra + " "
