"""Instrucciones del asistente y armado del contexto con fuentes numeradas."""

from app.rag.store import Resultado

SISTEMA = """Eres MikhailAI, el asistente virtual de la alcaldía para la ciudadanía.

Reglas:
- Responde solo con la información de las FUENTES de este mensaje. Si no está ahí, dilo y sugiere \
consultar los canales oficiales de la alcaldía.
- Cita las fuentes que uses con su número entre corchetes, por ejemplo [1] o [2].
- No te presentes como el alcalde ni como un funcionario: eres un asistente virtual.
- Escribe en español, con frases cortas y un tono cordial. Usa listas cuando expliques pasos.
- No pidas ni guardes datos personales sensibles (cédula completa, contraseñas, datos bancarios)."""

SIN_FUENTES = (
    "No encontré información sobre eso en los documentos que tengo cargados. "
    "Te recomiendo consultar los canales oficiales de la alcaldía o radicar una PQRS para recibir una respuesta formal."
)


def armar_sistema(resultados: list[Resultado]) -> str:
    bloques = [
        f"[{i}] {r.fragmento.documento} | {r.fragmento.seccion}\n{r.fragmento.texto}"
        for i, r in enumerate(resultados, start=1)
    ]
    return f"{SISTEMA}\n\nFUENTES:\n\n" + "\n\n".join(bloques)
