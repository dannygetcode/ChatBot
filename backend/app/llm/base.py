"""Interfaz común para todos los proveedores de modelos de lenguaje (ADR 0002)."""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Mensaje:
    rol: Literal["user", "assistant"]
    contenido: str


class LLMError(RuntimeError):
    """Error al hablar con el proveedor, con un mensaje apto para el ciudadano."""


class LLMProvider(ABC):
    nombre: str
    modelo: str

    @abstractmethod
    def transmitir(self, sistema: str, mensajes: list[Mensaje]) -> AsyncIterator[str]:
        """Devuelve la respuesta por partes, a medida que el modelo la genera."""
