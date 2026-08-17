"""
Observabilidad por log, no por traza.

Una línea de log en formato EMF (Embedded Metric Format) y Amazon CloudWatch
la convierte en métrica, sin ninguna llamada a la API en el hot path.

La trampa que sí cuesta: un ID de alta cardinalidad (student_id) como dimensión
son miles de métricas custom, cientos de dólares al mes. Los IDs van al cuerpo
del log, NUNCA a la dimensión.
"""
import json


def emit_emf(agent: str, model: str, latency_ms: float, cost_usd: float,
             student_id: str | None = None) -> None:
    record = {
        "_aws": {
            "CloudWatchMetrics": [{
                "Namespace": "aula/Agents",
                "Dimensions": [["AgentName", "ModelUsed"]],  # baja cardinalidad
                "Metrics": [{"Name": "LatencyMs"}, {"Name": "CostUsd"}],
            }],
        },
        # dimensiones (se vuelven métricas)
        "AgentName": agent,
        "ModelUsed": model,
        # valores
        "LatencyMs": round(latency_ms, 1),
        "CostUsd": round(cost_usd, 6),
    }
    if student_id:
        record["studentId"] = student_id   # al CUERPO, no a Dimensions
    print(json.dumps(record))
