"""Evaluación de la recuperación sobre preguntas fijas (RNF-05).

Mide, con el modelo de embeddings real:
- acierto@1 y acierto@k: si el documento esperado sale primero o entre los k recuperados.
- MRR: posición promedio del documento esperado.
- rechazo: porcentaje de preguntas fuera de tema que no recuperan ninguna fuente.

Uso: uv run python -m eval.evaluar [--min-acierto 0.85]
Sale con código 1 si acierto@k queda por debajo del mínimo (así falla en CI).
"""

import argparse
import sys
from pathlib import Path

import yaml

from app.config import get_settings
from app.rag.embeddings import FastEmbedEmbedder
from app.rag.ingest import ingerir_carpeta
from app.rag.store import InMemoryStore, filtrar

RAIZ = Path(__file__).parents[1]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--min-acierto", type=float, default=0.85)
    args = parser.parse_args()

    s = get_settings()
    embedder, store = FastEmbedEmbedder(s.embedding_model), InMemoryStore()
    ingerir_carpeta(RAIZ / s.knowledge_dir, embedder, store)
    casos = yaml.safe_load((RAIZ / "eval" / "preguntas.yaml").read_text(encoding="utf-8"))
    dentro = [c for c in casos if c["documento"]]
    fuera = [c for c in casos if not c["documento"]]

    acierto1 = acierto_k = rr = rechazos = 0.0
    for caso in casos:
        resultados = store.buscar(embedder.embed([caso["pregunta"]])[0], s.top_k)
        docs = [r.fragmento.documento for r in filtrar(resultados, s.min_score, s.relative_score)]
        if not caso["documento"]:
            rechazos += not docs
            print(f"{'OK' if not docs else 'PASA':>6}  {caso['pregunta']}  ->  {docs[:1]}")
            continue
        posicion = docs.index(caso["documento"]) + 1 if caso["documento"] in docs else None
        acierto1 += posicion == 1
        acierto_k += posicion is not None
        rr += 1 / posicion if posicion else 0
        print(f"{f'#{posicion}' if posicion else 'FALLA':>6}  {caso['pregunta']}  ->  {docs[:2]}")

    n = len(dentro)
    print(f"\nDentro de tema ({n}): acierto@1 {acierto1 / n:.0%} | ", end="")
    print(f"acierto@{s.top_k} {acierto_k / n:.0%} | MRR {rr / n:.2f}")
    print(f"Fuera de tema ({len(fuera)}): rechazo {rechazos / max(len(fuera), 1):.0%}  (umbral {s.min_score})")
    return 0 if acierto_k / n >= args.min_acierto else 1


if __name__ == "__main__":
    sys.exit(main())
