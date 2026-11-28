"""Embeddings locales y gratuitos (FastEmbed) y una variante determinista para pruebas."""

import hashlib
import re
from abc import ABC, abstractmethod

import numpy as np


class Embedder(ABC):
    dimension: int

    @abstractmethod
    def embed(self, textos: list[str]) -> np.ndarray:
        """Devuelve una matriz (n, dimension) con vectores normalizados."""


def _normalizar(m: np.ndarray) -> np.ndarray:
    normas = np.linalg.norm(m, axis=1, keepdims=True)
    return m / np.where(normas == 0, 1, normas)


class FastEmbedEmbedder(Embedder):
    """Modelo multilingüe que corre en CPU. La primera vez descarga el modelo y lo deja en caché."""

    def __init__(self, modelo: str):
        from fastembed import TextEmbedding

        self._modelo = TextEmbedding(model_name=modelo)
        self.dimension = len(next(iter(self._modelo.embed(["prueba"]))))

    def embed(self, textos: list[str]) -> np.ndarray:
        return _normalizar(np.array(list(self._modelo.embed(textos)), dtype=np.float32))


class HashEmbedder(Embedder):
    """Bolsa de palabras con hashing: sin red ni descargas. Solo para pruebas automáticas."""

    def __init__(self, dimension: int = 4096):
        self.dimension = dimension

    def embed(self, textos: list[str]) -> np.ndarray:
        m = np.zeros((len(textos), self.dimension), dtype=np.float32)
        for i, texto in enumerate(textos):
            for palabra in re.findall(r"\w+", texto.lower()):
                if len(palabra) > 3:
                    raiz = palabra[:5]  # recorte simple: "pagar" y "pago" comparten "pago"... casi siempre
                    h = int(hashlib.md5(raiz.encode()).hexdigest(), 16)
                    m[i, h % self.dimension] += 1.0
        return _normalizar(m)
