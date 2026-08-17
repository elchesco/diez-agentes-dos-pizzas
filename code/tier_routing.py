"""
El 90/10: un modelo por tarea.

7 agentes en Amazon Nova Lite, 2 en Amazon Nova Pro (lo que LEE el estudiante),
1 con Amazon Titan Embeddings. El 90% de las llamadas al modelo van al tier
económico, y el costo por duda baja a unos 0.004 dólares.

Validado por shadow run: Nova Lite clasifica con ~98.5% de acuerdo contra
Nova Pro en esta tarea. El tier se elige por dificultad, no por default.
"""
from base_agent import MODEL_LITE, MODEL_PRO, MODEL_EMB

# agente -> tier de modelo
TIER = {
    "classifier":   MODEL_LITE,   # enruta la intención
    "extractor":    MODEL_LITE,   # curso + concepto
    "retriever":    MODEL_EMB,    # búsqueda semántica (no es chat)
    "enricher":     MODEL_LITE,   # temario + progreso
    "synthesizer":  MODEL_PRO,    # explicación fundamentada  <- lo LEE el alumno
    "drafter":      MODEL_PRO,    # feedback del ejercicio    <- lo LEE el alumno
    "summarizer":   MODEL_LITE,   # condensa el hilo
    "recommender":  MODEL_LITE,   # siguiente lección
    "action_plan":  MODEL_LITE,   # plan de 3 pasos
    "quality_judge": MODEL_LITE,  # evalúa a los otros 9
}


def tier_mix() -> dict[str, int]:
    """Cuántos agentes por tier. El punto de costo del sistema."""
    counts: dict[str, int] = {}
    for model in TIER.values():
        counts[model] = counts.get(model, 0) + 1
    return counts


if __name__ == "__main__":
    for model, n in tier_mix().items():
        print(f"{n:>2}x  {model}")
    # 7x amazon.nova-lite-v1:0
    # 2x amazon.nova-pro-v1:0
    # 1x amazon.titan-embed-text-v2:0
