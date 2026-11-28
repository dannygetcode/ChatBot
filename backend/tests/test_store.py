from app.rag.chunking import Fragmento
from app.rag.embeddings import HashEmbedder
from app.rag.store import InMemoryStore


def _frag(doc, texto, orden=0):
    return Fragmento(doc, "Sección", texto, orden)


def test_busca_el_fragmento_mas_parecido():
    emb, store = HashEmbedder(), InMemoryStore()
    frags = [_frag("a.md", "pago del impuesto predial"), _frag("b.md", "horario del transporte público")]
    for f in frags:
        store.reemplazar_documento(f.documento, [f], emb.embed([f.texto]))
    resultado = store.buscar(emb.embed(["¿cómo pago el predial?"])[0], k=1)
    assert resultado[0].fragmento.documento == "a.md"


def test_reemplazar_documento_borra_la_version_anterior():
    emb, store = HashEmbedder(), InMemoryStore()
    store.reemplazar_documento("a.md", [_frag("a.md", "uno"), _frag("a.md", "dos", 1)], emb.embed(["uno", "dos"]))
    store.reemplazar_documento("b.md", [_frag("b.md", "tres")], emb.embed(["tres"]))
    store.reemplazar_documento("a.md", [_frag("a.md", "nuevo")], emb.embed(["nuevo"]))
    assert store.contar() == 2


def test_store_vacio():
    assert InMemoryStore().buscar(HashEmbedder().embed(["hola"])[0], k=3) == []


def test_filtrar_quita_fuentes_lejanas_del_mejor():
    from app.rag.store import Resultado, filtrar

    rs = [Resultado(_frag("a.md", "x"), p) for p in (0.6, 0.5, 0.4, 0.2)]
    assert [r.puntaje for r in filtrar(rs, minimo=0.25, relativo=0.8)] == [0.6, 0.5]
    assert [r.puntaje for r in filtrar(rs, minimo=0.25, relativo=0.0)] == [0.6, 0.5, 0.4]
    assert filtrar([], 0.25, 0.8) == []
