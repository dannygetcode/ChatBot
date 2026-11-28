import pytest

from app.config import Settings
from app.llm.anthropic_provider import AnthropicProvider
from app.llm.factory import crear_proveedor
from app.llm.openai_compatible import OpenAICompatibleProvider


def _s(**kw):
    return Settings(_env_file=None, **kw)


@pytest.mark.parametrize(
    "proveedor,clave", [("ollama", {}), ("groq", {"groq_api_key": "k"}), ("gemini", {"gemini_api_key": "k"})]
)
def test_proveedores_gratuitos_usan_la_api_compatible(proveedor, clave):
    p = crear_proveedor(_s(llm_provider=proveedor, **clave))
    assert isinstance(p, OpenAICompatibleProvider) and p.nombre == proveedor


def test_anthropic_usa_el_modelo_por_defecto():
    p = crear_proveedor(_s(llm_provider="anthropic", anthropic_api_key="k"))
    assert isinstance(p, AnthropicProvider) and p.modelo == "claude-opus-5-5"


def test_el_modelo_se_puede_cambiar():
    assert crear_proveedor(_s(llm_provider="ollama", llm_model="qwen2.5")).modelo == "qwen2.5"


def test_falta_la_clave():
    with pytest.raises(ValueError, match="GROQ_API_KEY"):
        crear_proveedor(_s(llm_provider="groq"))


async def test_extractivo_cita_la_primera_fuente():
    from app.llm.base import Mensaje

    p = crear_proveedor(_s(llm_provider="extractivo"))
    sistema = "Reglas\n\nFUENTES:\n\n[1] pqrs.md | Tiempos de respuesta\n15 días hábiles.\n\n[2] otro.md | X\nY"
    texto = "".join([t async for t in p.transmitir(sistema, [Mensaje("user", "¿plazo?")])])
    assert "**Tiempos de respuesta** (pqrs) [1]" in texto and "15 días hábiles." in texto and "Y" not in texto
