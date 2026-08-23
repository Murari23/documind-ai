"""
Shared state passed between LangGraph nodes. Kept as a plain TypedDict,
which is the pattern LangGraph expects for its state machine.
"""
from typing import TypedDict, Optional

from app.schemas import SourceChunk


class AgentState(TypedDict, total=False):
    session_id: str
    question: str
    route: str                     # "rag" | "tool" | "direct"
    context: str                   # retrieved RAG context (if any)
    sources: list[SourceChunk]     # RAG sources (if any)
    tool_result: Optional[str]     # MCP tool output (if any)
    answer: str                    # final answer to return to the user
