"""Contrato de la API con el frontend."""

from typing import Literal

from pydantic import BaseModel, Field


class MensajeIn(BaseModel):
    rol: Literal["user", "assistant"]
    contenido: str = Field(max_length=8000)


class ChatIn(BaseModel):
    mensaje: str = Field(min_length=1, max_length=2000)
    historial: list[MensajeIn] = Field(default_factory=list, max_length=40)


class SaludOut(BaseModel):
    estado: Literal["ok"]
    proveedor: str
    modelo: str
    fragmentos: int


class DocumentoOut(BaseModel):
    documento: str
    fragmentos: int
