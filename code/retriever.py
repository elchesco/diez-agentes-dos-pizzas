"""
pgvector, no Amazon OpenSearch Service.

A escala de miles de embeddings, el vector vive en la misma Amazon RDS que ya
pagas. Amazon Titan Embeddings para embeber la duda (no un LLM de chat), pgvector
con índice HNSW para el retrieval, y prefiltro por curso ANTES del ANN.

El embedding se cachea: en caliente, solo la duda nueva pega a Amazon Bedrock.
"""
from base_agent import MODEL_EMB

# La consulta clave. Distancia coseno (<=>) con índice HNSW (recall ~98%),
# prefiltrando por curso para no escanear toda la tabla.
RETRIEVE_SQL = """
SELECT contenido, resolucion
FROM dudas_embedding
WHERE curso_id = :curso
ORDER BY embedding <=> :q
LIMIT :k;
"""


async def retrieve(db, curso_id: str, query_embedding: list[float], k: int = 5):
    """Las k dudas pasadas más parecidas del mismo curso, con su resolución.
    Esa es la materia prima del synthesizer."""
    rows = await db.fetch(RETRIEVE_SQL, curso=curso_id, q=query_embedding, k=k)
    return [(r["contenido"], r["resolucion"]) for r in rows]


# Setup, una sola vez:
#   CREATE EXTENSION IF NOT EXISTS vector;
#   ALTER TABLE dudas_embedding ADD COLUMN embedding vector(1024);
#   CREATE INDEX ON dudas_embedding USING hnsw (embedding vector_cosine_ops);
