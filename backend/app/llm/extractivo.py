"""Modo sin modelo de lenguaje: responde con el fragmento más relevante, citado.

No genera texto nuevo, así que no puede inventar. Sirve como demo sin claves ni GPU
y como respaldo cuando no hay ningún proveedor disponible.
"""

import re
from collections.abc import AsyncIterator

from app.llm.base import LLMProvider, Mensaje

PRIMERA_FUENTE = re.compile(r"\[1\] (?P<doc>[^|\n]+) \| (?P<seccion>[^\n]+)\n(?P<texto>.+?)(?:\n\n\[2\]|\Z)", re.S)


class ExtractivoProvider(LLMProvider):
    nombre = "extractivo"
    modelo = "sin modelo"

    async def transmitir(self, sistema: str, mensajes: list[Mensaje]) -> AsyncIterator[str]:
        m = PRIMERA_FUENTE.search(sistema)
        if not m:
            yield "No encontré un fragmento para responder."
            return
        documento = m["doc"].strip().removesuffix(".md")
        respuesta = f"Esto es lo que dice **{m['seccion'].strip()}** ({documento}) [1]:\n\n{m['texto'].strip()}"
        for palabra in respuesta.split(" "):
            yield palabra + " "
