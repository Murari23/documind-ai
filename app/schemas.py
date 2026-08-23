from typing import List, Optional, Literal
from pydantic import BaseModel


class IngestResponse(BaseModel):
    document_id: str
    filename: str
    chunks_indexed: int


class SourceChunk(BaseModel):
    document_id: str
    filename: str
    chunk_index: int
    snippet: str


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    route: Literal["rag", "tool", "direct_llm"]
    sources: List[SourceChunk] = []
