"""
Wraps the embedding model so the rest of the app doesn't depend on a
specific provider's SDK directly.
"""
from langchain_openai import OpenAIEmbeddings

from app.config import settings

_embeddings = OpenAIEmbeddings(
    model=settings.embedding_model,
    api_key=settings.openai_api_key,
)


def get_embeddings_client() -> OpenAIEmbeddings:
    return _embeddings


def embed_texts(texts: list[str]) -> list[list[float]]:
    return _embeddings.embed_documents(texts)


def embed_query(text: str) -> list[float]:
    return _embeddings.embed_query(text)
