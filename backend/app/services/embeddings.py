"""Wraps the Sentence Transformers model. Loaded once and reused (loading it
per-request would be slow -- it's a ~80MB model)."""

from functools import lru_cache

from sentence_transformers import SentenceTransformer

from app.core.config import EMBEDDING_MODEL_NAME


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    return SentenceTransformer(EMBEDDING_MODEL_NAME)


def embed_texts(texts: list[str]) -> list[list[float]]:
    model = get_embedding_model()
    return model.encode(texts, show_progress_bar=False, batch_size=32).tolist()


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]
