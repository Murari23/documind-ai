"""
ChromaDB integration: a persistent local vector store for document chunks.
Each chunk is stored with metadata (document_id, filename, chunk_index) so
retrieval results can be traced back to their source for citations.
"""
import uuid

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import settings
from app.ingestion.embedder import embed_texts, embed_query

_client = chromadb.PersistentClient(
    path=settings.chroma_persist_dir,
    settings=ChromaSettings(anonymized_telemetry=False),
)

_collection = _client.get_or_create_collection(
    name=settings.chroma_collection_name,
    metadata={"hnsw:space": "cosine"},
)


def add_document_chunks(document_id: str, filename: str, chunks: list[str]) -> int:
    if not chunks:
        return 0

    embeddings = embed_texts(chunks)
    ids = [f"{document_id}-{i}" for i in range(len(chunks))]
    metadatas = [
        {"document_id": document_id, "filename": filename, "chunk_index": i}
        for i in range(len(chunks))
    ]

    _collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas,
    )
    return len(chunks)


def similarity_search(query: str, top_k: int | None = None, document_id: str | None = None) -> list[dict]:
    """
    Returns a list of {text, metadata, distance} dicts, ordered by relevance.
    Optionally filters to a single document via metadata filtering.
    """
    query_embedding = embed_query(query)
    where_filter = {"document_id": document_id} if document_id else None

    results = _collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k or settings.retrieval_top_k,
        where=where_filter,
    )

    hits = []
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for text, metadata, distance in zip(documents, metadatas, distances):
        hits.append({"text": text, "metadata": metadata, "distance": distance})
    return hits


def new_document_id() -> str:
    return str(uuid.uuid4())
