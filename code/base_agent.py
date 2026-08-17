"""
Un agente es una clase, no un framework.

BaseAgent da tres cosas gratis a cada agente en unas cuantas líneas:
  1. el tier de modelo (lo fija el agente, no el default)
  2. la métrica EMF por corrida (latencia, tokens, costo)
  3. el gancho para quota / caching

No LangChain (deps transitivas, debuggeas su grafo), no Amazon Bedrock Agents
(lock in del "cómo": pierdes modelo-económico-por-paso y evaluación-por-paso).
"""
from __future__ import annotations
import time
from dataclasses import dataclass

from emf import emit_emf

MODEL_LITE = "amazon.nova-lite-v1:0"          # 7 agentes: económico
MODEL_PRO = "amazon.nova-pro-v1:0"            # 2 agentes: lo que LEE el estudiante
MODEL_EMB = "amazon.titan-embed-text-v2:0"   # 1 agente: retrieval


@dataclass
class AgentOutput:
    text: str
    cost_usd: float
    tokens: int


class BaseAgent:
    name: str = "base"
    default_model: str = MODEL_LITE

    async def run(self, input, ctx) -> AgentOutput:
        raise NotImplementedError

    async def execute(self, input, ctx) -> AgentOutput:
        t0 = time.monotonic()
        out = await self.run(input, ctx)          # lógica del agente
        emit_emf(
            agent=self.name,
            model=self.default_model,
            latency_ms=(time.monotonic() - t0) * 1000,
            cost_usd=out.cost_usd,
        )
        return out


class DrafterAgent(BaseAgent):
    name, default_model = "drafter", MODEL_PRO   # premium: el feedback lo lee el alumno

    async def run(self, input, ctx) -> AgentOutput:
        # ejecuta el código del estudiante en un sandbox y funda el feedback
        # en la salida real, luego llama al modelo premium.
        ...
