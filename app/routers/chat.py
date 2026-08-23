"""
Chat endpoint: runs the LangGraph agent workflow for a single turn.
Conversation state per session is intentionally minimal here (stateless
per call) — see README for how to extend this with persisted history.
"""
import logging

from fastapi import APIRouter, HTTPException, status

from app.agent.graph import agent_graph
from app.schemas import ChatRequest, ChatResponse

logger = logging.getLogger("documind.chat")
router = APIRouter(prefix="/api/v1/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest):
    if not payload.message.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Message cannot be empty")

    try:
        result_state = agent_graph.invoke(
            {"session_id": payload.session_id, "question": payload.message}
        )
    except Exception:
        logger.exception("Agent workflow failed for session=%s", payload.session_id)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Agent failed to produce a response")

    return ChatResponse(
        session_id=payload.session_id,
        answer=result_state.get("answer", "I wasn't able to generate a response."),
        route=result_state.get("route", "direct"),
        sources=result_state.get("sources", []),
    )
