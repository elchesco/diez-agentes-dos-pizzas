"""
Resiliencia sin inflar la factura.

El estudiante espera unos 2 segundos. Amazon Bedrock puede responder 429 en picos.
Un pipeline serio degrada, no revienta:
  1. retry con backoff acotado por el presupuesto de latencia (2 intentos)
  2. fallback de tier: si Nova Pro está throttled, degrada a Nova Lite

Provisioned Throughput solo si el 429 es crónico (y costoso), no para un pico.
"""
import asyncio

from base_agent import MODEL_LITE, MODEL_PRO


class ThrottlingException(Exception):
    ...


def jitter() -> float:
    # jitter determinista por intento en el ejemplo; en prod, aleatorio acotado.
    return 0.05


async def invoke(prompt, model, timeout_ms, confidence_penalty=0.0):
    """Stub: aquí va boto3 bedrock-runtime invoke_model."""
    ...


async def invoke_resilient(prompt, primary=MODEL_PRO, fallback=MODEL_LITE,
                           budget_ms=2500):
    for attempt in range(2):                      # acotado, no reintenta 5s si esperan 2
        try:
            return await invoke(prompt, model=primary, timeout_ms=budget_ms)
        except ThrottlingException:
            await asyncio.sleep(min(0.2 * 2 ** attempt + jitter(), 0.6))
    # sigue throttled: una respuesta buena-suficiente le gana a un error
    return await invoke(prompt, model=fallback, timeout_ms=budget_ms,
                        confidence_penalty=0.15)
