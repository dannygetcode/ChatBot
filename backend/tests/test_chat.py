import pytest

from app.llm.base import LLMError, Mensaje
from app.rag.prompts import SIN_FUENTES


async def _eventos(servicio, pregunta, historial=None):
    return [ev async for ev in servicio.responder(pregunta, historial or [])]


@pytest.mark.asyncio
async def test_responde_con_fuentes_y_las_pasa_al_modelo(servicio, llm):
    eventos = await _eventos(servicio, "¿Cuáles placas tienen pico y placa el lunes?")
    fuentes = eventos[0].datos
    assert eventos[0].tipo == "fuentes" and fuentes
    assert fuentes[0]["documento"] == "movilidad-pico-y-placa.md"
    assert "[1] movilidad-pico-y-placa.md" in llm.ultimo_sistema
    assert eventos[-1].tipo == "fin" and eventos[-1].datos == {"con_fuentes": True}


@pytest.mark.asyncio
async def test_sin_fuentes_no_llama_al_modelo(servicio, llm):
    eventos = await _eventos(servicio, "xyzzy qwerty asdfgh")
    assert eventos[0].datos == []
    assert eventos[1].datos == SIN_FUENTES
    assert llm.ultimo_sistema is None


@pytest.mark.asyncio
async def test_recorta_el_historial(servicio, llm):
    historial = [Mensaje("user", f"mensaje {i}") for i in range(30)]
    await _eventos(servicio, "¿Cómo radico una PQRS?", historial)
    assert len(llm.ultimos_mensajes) == 11  # 10 de historial + la pregunta


@pytest.mark.asyncio
async def test_error_del_proveedor_llega_como_evento(servicio, llm):
    async def falla(*_):
        raise LLMError("No hay conexión con groq.")
        yield  # pragma: no cover

    llm.transmitir = falla
    eventos = await _eventos(servicio, "¿Cómo radico una PQRS?")
    assert ("error", "No hay conexión con groq.") in [(e.tipo, e.datos) for e in eventos]


def test_el_sistema_no_se_presenta_como_alcalde():
    from app.rag.prompts import SISTEMA

    assert "No te presentes como el alcalde" in SISTEMA
