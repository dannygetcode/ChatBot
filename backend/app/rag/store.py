"""Base vectorial: en memoria para desarrollo y pruebas, PostgreSQL + pgvector para producción."""

from abc import ABC, abstractmethod
from dataclasses import dataclass

import numpy as np

from app.rag.chunking import Fragmento


@dataclass(frozen=True)
class Resultado:
    fragmento: Fragmento
    puntaje: float  # similitud de coseno, de -1 a 1


def filtrar(resultados: list[Resultado], minimo: float, relativo: float) -> list[Resultado]:
    """Conserva los resultados que superan el umbral absoluto y quedan cerca del mejor.

    El corte relativo quita fuentes de relleno: con relativo=0.8 se descarta todo lo que
    tenga menos del 80 % del puntaje del primer resultado.
    """
    if not resultados:
        return []
    corte = max(minimo, resultados[0].puntaje * relativo)
    return [r for r in resultados if r.puntaje >= corte]


class VectorStore(ABC):
    @abstractmethod
    def reemplazar_documento(self, documento: str, fragmentos: list[Fragmento], vectores: np.ndarray) -> None:
        """Borra los fragmentos anteriores del documento y guarda los nuevos."""

    @abstractmethod
    def buscar(self, vector: np.ndarray, k: int) -> list[Resultado]:
        """Devuelve los k fragmentos más parecidos, del más al menos relevante."""

    @abstractmethod
    def contar(self) -> int: ...


class InMemoryStore(VectorStore):
    def __init__(self) -> None:
        self._fragmentos: list[Fragmento] = []
        self._vectores: np.ndarray | None = None

    def reemplazar_documento(self, documento, fragmentos, vectores):
        conservar = [i for i, f in enumerate(self._fragmentos) if f.documento != documento]
        previos = self._vectores[conservar] if self._vectores is not None and conservar else None
        self._fragmentos = [self._fragmentos[i] for i in conservar] + list(fragmentos)
        self._vectores = vectores if previos is None else np.vstack([previos, vectores])

    def buscar(self, vector, k):
        if self._vectores is None or not self._fragmentos:
            return []
        puntajes = self._vectores @ vector
        mejores = np.argsort(-puntajes)[:k]
        return [Resultado(self._fragmentos[i], float(puntajes[i])) for i in mejores]

    def contar(self):
        return len(self._fragmentos)


class PgVectorStore(VectorStore):
    def __init__(self, url: str, dimension: int):
        import psycopg
        from pgvector.psycopg import register_vector

        self._conn = psycopg.connect(url, autocommit=True)
        self._conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        register_vector(self._conn)
        self._conn.execute(
            f"""CREATE TABLE IF NOT EXISTS fragmentos (
                id BIGSERIAL PRIMARY KEY,
                documento TEXT NOT NULL,
                seccion TEXT NOT NULL,
                orden INT NOT NULL,
                texto TEXT NOT NULL,
                embedding vector({dimension}) NOT NULL
            )"""
        )
        self._conn.execute("CREATE INDEX IF NOT EXISTS fragmentos_documento ON fragmentos (documento)")

    def reemplazar_documento(self, documento, fragmentos, vectores):
        with self._conn.transaction():
            self._conn.execute("DELETE FROM fragmentos WHERE documento = %s", (documento,))
            with self._conn.cursor() as cur:
                cur.executemany(
                    "INSERT INTO fragmentos (documento, seccion, orden, texto, embedding) VALUES (%s, %s, %s, %s, %s)",
                    [(f.documento, f.seccion, f.orden, f.texto, v) for f, v in zip(fragmentos, vectores, strict=True)],
                )

    def buscar(self, vector, k):
        filas = self._conn.execute(
            """SELECT documento, seccion, texto, orden, 1 - (embedding <=> %s) AS puntaje
               FROM fragmentos ORDER BY embedding <=> %s LIMIT %s""",
            (vector, vector, k),
        ).fetchall()
        return [Resultado(Fragmento(d, s, t, o), float(p)) for d, s, t, o, p in filas]

    def contar(self):
        return self._conn.execute("SELECT count(*) FROM fragmentos").fetchone()[0]
