"""Embedding generation stub.

Future scope: turn article text into a vector (`app.database.models.EMBEDDING_DIM`
dimensions) for similarity search against `app.database.models.Article.embedding`
(pgvector). Not implemented in the starter project — no embedding model is
wired up yet, local (via Ollama) or otherwise.
"""

from __future__ import annotations

from app.database.models import EMBEDDING_DIM


def generate_embedding(text: str) -> list[float]:
    """Generate an embedding vector for `text`.

    Starter-project stub: raises NotImplementedError. Will eventually call a
    local embedding model (e.g. via Ollama) or a hosted embeddings API.
    """
    raise NotImplementedError(
        f"Embedding generation is not implemented yet (target dim={EMBEDDING_DIM})."
    )
