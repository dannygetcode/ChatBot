"""División de documentos en fragmentos que respetan los títulos de sección (ADR 0003)."""

import re
from dataclasses import dataclass

TITULO = re.compile(r"^(#{1,3})\s+(.+?)\s*$")


@dataclass(frozen=True)
class Fragmento:
    documento: str
    seccion: str
    texto: str
    orden: int


def dividir_en_secciones(texto: str) -> list[tuple[str, str]]:
    """Devuelve pares (título de sección, contenido). El texto antes del primer título va como 'Introducción'."""
    secciones: list[tuple[str, list[str]]] = [("Introducción", [])]
    for linea in texto.splitlines():
        m = TITULO.match(linea)
        if m and len(m.group(1)) >= 2:
            secciones.append((m.group(2), []))
        elif not (m and len(m.group(1)) == 1):  # el título principal (#) no es contenido
            secciones[-1][1].append(linea)
    return [(t, "\n".join(c).strip()) for t, c in secciones if "\n".join(c).strip()]


def _partir_linea(linea: str, max_palabras: int, solape: int) -> list[str]:
    """Parte una línea más larga que el límite (un párrafo extenso) en ventanas de palabras."""
    palabras = linea.split()
    if len(palabras) <= max_palabras:
        return [linea]
    paso = max_palabras - solape
    return [" ".join(palabras[i : i + max_palabras]) for i in range(0, len(palabras) - solape, paso)]


def fragmentar(documento: str, texto: str, max_palabras: int = 180, solape: int = 30) -> list[Fragmento]:
    """Divide cada sección en fragmentos de hasta `max_palabras`, sin cortar líneas.

    Agrupa líneas completas para conservar tablas, listas y párrafos. Cada fragmento nuevo
    repite las últimas líneas del anterior hasta sumar unas `solape` palabras.
    """
    if solape >= max_palabras:
        raise ValueError("El solape debe ser menor que el tamaño del fragmento")
    fragmentos: list[Fragmento] = []
    for seccion, contenido in dividir_en_secciones(texto):
        lineas = [p for linea in contenido.splitlines() for p in _partir_linea(linea, max_palabras, solape)]
        actual: list[str] = []
        for linea in lineas:
            if actual and sum(len(x.split()) for x in actual + [linea]) > max_palabras:
                fragmentos.append(Fragmento(documento, seccion, "\n".join(actual).strip(), len(fragmentos)))
                arrastre: list[str] = []
                for previa in reversed(actual):
                    if sum(len(x.split()) for x in arrastre) >= solape:
                        break
                    arrastre.insert(0, previa)
                # Si el arrastre ocupa casi todo el fragmento no se repite, para no ciclar.
                actual = arrastre if sum(len(x.split()) for x in arrastre) < max_palabras - solape else []
            actual.append(linea)
        if "\n".join(actual).strip():
            fragmentos.append(Fragmento(documento, seccion, "\n".join(actual).strip(), len(fragmentos)))
    return fragmentos
