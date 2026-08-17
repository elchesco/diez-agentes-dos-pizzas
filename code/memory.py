"""
Memoria: tus filas ya son la memoria.  (slide oculta de la charla)

AgentCore Memory ofrece memoria semántica gestionada. Pero la memoria de Aula
(qué respuestas sirvieron por tema) YA está en filas de Postgres. Leer ~20 filas,
agruparlas y meterlas al prompt como un bloque de historial son unas 120 líneas
y ~50 ms. No gana por económico, gana por simplicidad y por no necesitar servicio
nuevo. A 1,000 usuarios es un SELECT indexado.

Prompt caching: ese bloque de historial es estable entre llamadas de la misma
duda. Ordena de más estable a más volátil y Amazon Bedrock cachea el prefijo,
la mitad del gasto de tokens.
"""
from __future__ import annotations

HISTORY_SQL = """
SELECT pregunta, resolucion, util
FROM dudas
WHERE curso_id = :curso AND tema = :tema AND resuelta = true
ORDER BY util DESC, creada_en DESC
LIMIT 20;
"""


async def build_topic_context(db, curso_id: str, tema: str) -> str:
    """La 'memoria semántica' no es magia: lee el tema, agrupa lo que sirvió,
    y devuelve un bloque estable para el prompt (cacheable)."""
    rows = await db.fetch(HISTORY_SQL, curso=curso_id, tema=tema)
    if not rows:
        return ""
    utiles = [r for r in rows if r["util"]]
    lineas = [f"- P: {r['pregunta']}\n  R: {r['resolucion']}" for r in utiles]
    return "### HISTORIAL (lo que ya funcionó en este tema)\n" + "\n".join(lineas)


def build_prompt(system: str, historial: str, duda: str) -> list[dict]:
    """Orden: estable -> volátil. Amazon Bedrock cachea el prefijo estable."""
    return [
        {"role": "system", "content": system},      # más estable
        {"role": "system", "content": historial},   # estable por duda
        {"role": "user", "content": duda},           # volátil
    ]
