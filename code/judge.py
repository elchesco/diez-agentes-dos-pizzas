"""
Evaluación: eval propio, no AgentCore Evals.  (slide oculta de la charla)

El quality_judge (Amazon Nova Lite) puntúa cada respuesta de 0 a 1 y escribe los
scores en Postgres (JSONB). Evaluar es más fácil y económico que generar.

- Corre asíncrono, en paralelo: NO bloquea la respuesta del estudiante.
- scores es JSONB: agregar un eje nuevo no requiere migración.
- No juzgues Nova Lite con Nova Lite para root cause (sesgo de auto preferencia):
  el continuo va en Lite; el análisis de una regresión sube a Claude Sonnet, offline.
- Muestreo: 10% en vivo + 100% de entregas (el feedback de ejercicios, por riesgo).
"""
from __future__ import annotations
import json

from base_agent import BaseAgent, MODEL_LITE

JUDGE_PROMPT = """Eres un evaluador. Puntúa la RESPUESTA de 0 a 1 en cada eje.
Devuelve SOLO JSON, sin prosa:
{"evidence_grounded": <0-1>, "clarity": <0-1>, "confidence_calib": <0-1>}
- evidence_grounded: ¿se apoya en el HISTORIAL, no inventa?
- clarity: ¿se entiende?
- confidence_calib: ¿la confianza declarada coincide con la calidad real?
"""


class QualityJudge(BaseAgent):
    name, default_model = "quality_judge", MODEL_LITE   # evaluar < generar

    async def run(self, input, ctx):
        raw = await self.call_model(JUDGE_PROMPT, input.historial, input.respuesta)
        scores = json.loads(_extract_json(raw))
        await ctx.db.execute(
            "UPDATE respuestas SET scores = :s WHERE id = :id",
            s=json.dumps(scores), id=input.respuesta_id,   # JSONB: cero migración
        )
        return scores


def _extract_json(text: str) -> str:
    a, b = text.find("{"), text.rfind("}")
    return text[a:b + 1] if a >= 0 and b > a else "{}"


# Un worker cada 15 min agrega los scores y dispara alerta si un eje cae > 10
# puntos en 24 h (p.ej. confidence_calib 0.78 -> 0.66). El root cause lo hace
# Claude Sonnet, offline. Todo con ~430 líneas y unos 10 centavos al mes.
