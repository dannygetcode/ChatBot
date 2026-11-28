import json


def _leer_sse(texto):
    eventos = []
    for bloque in texto.strip().split("\n\n"):
        lineas = dict(linea.split(": ", 1) for linea in bloque.splitlines())
        eventos.append((lineas["event"], json.loads(lineas["data"])))
    return eventos


def test_salud(cliente):
    r = cliente.get("/api/salud")
    assert r.status_code == 200
    assert r.json()["proveedor"] == "fake" and r.json()["fragmentos"] > 0


def test_chat_transmite_eventos(cliente):
    r = cliente.post("/api/chat", json={"mensaje": "¿Qué descuentos por pronto pago tiene el impuesto predial?"})
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/event-stream")
    eventos = _leer_sse(r.text)
    assert eventos[0][0] == "fuentes"
    assert "impuesto-predial.md" in {f["documento"] for f in eventos[0][1]}
    assert eventos[-1][0] == "fin"
    assert "".join(d for t, d in eventos if t == "texto").strip()


def test_chat_valida_la_entrada(cliente):
    assert cliente.post("/api/chat", json={"mensaje": ""}).status_code == 422
    assert cliente.post("/api/chat", json={"mensaje": "x" * 2001}).status_code == 422


def test_cargar_documento_requiere_token(cliente):
    archivo = {"archivo": ("nuevo.md", b"## Biblioteca\nLa biblioteca abre a las 8.", "text/markdown")}
    assert cliente.post("/api/documentos", files=archivo).status_code == 403
    r = cliente.post("/api/documentos", files=archivo, headers={"X-Admin-Token": "secreto"})
    assert r.status_code == 200 and r.json() == {"documento": "nuevo.md", "fragmentos": 1}


def test_cargar_documento_rechaza_formatos(cliente):
    archivo = {"archivo": ("virus.exe", b"MZ", "application/octet-stream")}
    r = cliente.post("/api/documentos", files=archivo, headers={"X-Admin-Token": "secreto"})
    assert r.status_code == 415
