"""
Higher-level retrieval helper used by the RAG agent node: runs similarity
search and formats results both as an LLM-ready context string and as
structured SourceChunk objects for the API response.
"""
from app.rag.vector_store import similarity_search
from app.schemas import SourceChunk


def retrieve_context(query: str, top_k: int | None = None) -> tuple[str, list[SourceChunk]]:
    hits = similarity_search(query, top_k=top_k)

    if not hits:
        return "", []

    context_parts = []
    sources = []
    for hit in hits:
        meta = hit["metadata"]
        context_parts.append(f"[Source: {meta['filename']} - chunk {meta['chunk_index']}]\n{hit['text']}")
        sources.append(
            SourceChunk(
                document_id=meta["document_id"],
                filename=meta["filename"],
                chunk_index=meta["chunk_index"],
                snippet=hit["text"][:220],
            )
        )

    context_string = "\n\n---\n\n".join(context_parts)
    return context_string, sources
