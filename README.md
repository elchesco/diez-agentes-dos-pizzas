# Diez agentes en producción por el costo de dos pizzas al mes

Código de acompañamiento de la charla **AWS Summit CDMX 2026 (DEV302)**: un sistema multi agente en producción sobre Amazon Bedrock, con Q&A, feedback de ejercicios, recomendaciones, búsqueda y resumen, para unos 1,000 usuarios, por unos **28 dólares al mes**.

- Post: [Arquitectura de 10 agentes, 1k users, presupuesto: dos pizzas al mes](https://dev.to/aws-builders/arquitectura-de-10-agentes-1k-users-presupuesto-dos-pizzas-al-mes-gjg)
- Slides: [Speaker Deck](https://speakerdeck.com/elchesco/arquitectura-de-10-agentes-1k-users-presupuesto-dos-pizzas-al-mes)

> El caso es **ficticio**: *Aula*, una plataforma de cursos en línea con ~1,000 estudiantes. No es un producto real. Los números (latencia, costo por duda, picos de conexiones) salen de un sistema real. Los snippets son **ilustrativos**: muestran cada decisión de costo, no son un proyecto ejecutable completo.

## Las decisiones, en código

Cada archivo es una decisión de la charla. Los marcados con 🔒 estaban en slides que oculté por tiempo, pero el código va aquí completo.

| Archivo | Decisión |
|---|---|
| [`code/base_agent.py`](code/base_agent.py) | Un agente es una clase, no un framework. El tier y la métrica EMF salen gratis. |
| [`code/tier_routing.py`](code/tier_routing.py) | El 90/10: un modelo por tarea. 7 Amazon Nova Lite, 2 Amazon Nova Pro, 1 Amazon Titan. |
| [`code/retriever.py`](code/retriever.py) | pgvector, no Amazon OpenSearch. El vector vive en la Amazon RDS que ya pagas. |
| [`code/emf.py`](code/emf.py) | Observabilidad por log, no por traza. 1 línea EMF, sin PutMetricData. |
| [`code/resilience.py`](code/resilience.py) | 429 de Amazon Bedrock: backoff acotado + fallback de tier. Degrada, no revienta. |
| [`code/workers.py`](code/workers.py) | 🔒 Runtime: workers asyncio en AWS Fargate, no una Lambda por tarea. |
| [`code/memory.py`](code/memory.py) | 🔒 Tus filas ya son la memoria. Un SELECT indexado, no AgentCore Memory. |
| [`code/judge.py`](code/judge.py) | 🔒 Eval propio: el quality_judge puntúa a los otros 9, JSON no prosa. |
| [`code/security.py`](code/security.py) | 🔒 Guardrails en código + IAM mínimo (InvokeModel solo sobre tus 2 modelos). |

## Las cinco palancas

1. El piso fijo que no usas es tu mayor fuga: NAT, ALB, OCU.
2. Usa lo que ya pagas: pgvector, asyncio, filas como memoria.
3. Haz coincidir el tier del modelo con la dificultad de la tarea (el 90/10).
4. El patrón de uso elige la herramienta, no el default.
5. La pregunta correcta no es "¿uso managed?", es "¿qué NO quiero mantener?".

## Requisitos (si quieres correr los snippets)

Python 3.11+. Los archivos son fragmentos ilustrativos; los stubs de I/O
(`invoke`, `db.fetch`) marcan dónde conectas boto3 (`bedrock-runtime`) y tu pool
de Postgres. No hay secretos ni identificadores reales en el repo.

## Licencia

MIT. Ver [LICENSE](LICENSE).
