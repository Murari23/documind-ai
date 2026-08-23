"""
Splits cleaned document text into overlapping chunks suitable for embedding.
Uses LangChain's RecursiveCharacterTextSplitter, which tries to break on
paragraph/sentence boundaries before falling back to hard character cuts.
"""
from langchain.text_splitter import RecursiveCharacterTextSplitter

from app.config import settings


def chunk_text(text: str) -> list[str]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_text(text)
    return [c.strip() for c in chunks if c.strip()]
