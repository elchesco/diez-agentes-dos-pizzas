"""
Runtime: workers asyncio, no AWS Lambda por tarea.  (slide oculta de la charla)

Los trabajos programados (reindex, resumen semanal, barrido de evaluaciones,
recordatorios) corren como tareas asyncio dentro del contenedor de AWS Fargate
que YA está prendido para la API web. No una función Lambda por worker (función
+ rol + log group + alarma por cada uno, más cold starts).

El tradeoff real: no hay aislamiento de crash. Se mitiga con try/except por loop.

El break point honesto: con MÁS de una réplica, un cron in process dispara doble.
Ahí sí subes a Amazon EventBridge Scheduler apuntando a ECS RunTask (cerca de 0
dólares), con el worker asyncio de respaldo. Managed cuando el patrón lo justifica.
"""
from __future__ import annotations
import asyncio
import contextlib
import logging
from datetime import datetime, timezone

log = logging.getLogger("aula.workers")


async def _every(seconds: float, coro_factory, name: str):
    """Corre una tarea periódica. try/except por loop = aislamiento suave de crash."""
    while True:
        try:
            await coro_factory()
        except asyncio.CancelledError:
            # La línea que casi nadie escribe. Sin este re-raise, el worker se
            # traga la cancelación del shutdown y deja conexiones zombie que
            # saturan el pool en el siguiente deploy.
            raise
        except Exception:
            log.exception("worker %s falló, sigue vivo", name)
        await asyncio.sleep(seconds)


async def reindex_embeddings():
    ...


async def weekly_digest():
    ...


async def eval_sweep():
    ...


# --- arranque en el lifespan de FastAPI ---
# @asynccontextmanager
# async def lifespan(app):
#     tasks = [
#         asyncio.create_task(_every(900,  eval_sweep,        "eval_sweep")),
#         asyncio.create_task(_every(3600, reindex_embeddings,"reindex")),
#         asyncio.create_task(_every(86400, weekly_digest,    "weekly_digest")),
#     ]
#     yield
#     for t in tasks:                 # shutdown ordenado
#         t.cancel()
#     with contextlib.suppress(asyncio.CancelledError):
#         await asyncio.gather(*tasks)
