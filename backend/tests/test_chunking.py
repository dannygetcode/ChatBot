import pytest

from app.rag.chunking import dividir_en_secciones, fragmentar

DOC = """# Título del documento

Texto introductorio.

## Primera sección

Contenido uno.

## Segunda sección

Contenido dos.
"""


def test_respeta_las_secciones():
    secciones = dividir_en_secciones(DOC)
    assert [t for t, _ in secciones] == ["Introducción", "Primera sección", "Segunda sección"]
    assert "Título del documento" not in " ".join(c for _, c in secciones)


def test_fragmentos_largos_se_solapan():
    texto = "## Sección\n" + " ".join(f"p{i}" for i in range(400))
    frags = fragmentar("doc.md", texto, max_palabras=180, solape=30)
    assert len(frags) == 3
    assert frags[0].texto.split()[-30:] == frags[1].texto.split()[:30]
    assert all(f.seccion == "Sección" and f.documento == "doc.md" for f in frags)


def test_conserva_tablas_y_saltos_de_linea():
    texto = "## Pico y placa\n| Día | Placas |\n|---|---|\n| Lunes | 1 y 2 |"
    assert fragmentar("doc.md", texto)[0].texto == "| Día | Placas |\n|---|---|\n| Lunes | 1 y 2 |"


def test_lineas_cortas_se_agrupan_con_solape():
    texto = "## Sección\n" + "\n".join(" ".join(f"l{i}p{j}" for j in range(20)) for i in range(20))
    frags = fragmentar("doc.md", texto, max_palabras=100, solape=20)
    assert len(frags) > 1
    assert all(len(f.texto.split()) <= 100 for f in frags)
    assert frags[0].texto.splitlines()[-1] == frags[1].texto.splitlines()[0]


def test_documento_vacio_no_genera_fragmentos():
    assert fragmentar("vacio.md", "# Solo título\n") == []


def test_solape_invalido():
    with pytest.raises(ValueError):
        fragmentar("x.md", "texto", max_palabras=10, solape=10)
