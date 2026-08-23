"""
LangGraph node functions. Each node takes the current AgentState and
returns a partial state update. Keeping nodes small and single-purpose
makes the graph easy to reason about and extend with new routes/tools.
"""
import asyncio

from langchain_openai import ChatOpenAI

from app.config import settings
from app.mcp_tools.mcp_client import call_lookup_ticket, extract_ticket_id
from app.rag.prompts import (
    ROUTER_SYSTEM_PROMPT,
    RAG_ANSWER_PROMPT,
    TOOL_ANSWER_PROMPT,
    DIRECT_ANSWER_PROMPT,
)
from app.rag.retriever import retrieve_context
from app.agent.state import AgentState

_llm = ChatOpenAI(model=settings.llm_model, api_key=settings.openai_api_key, temperature=0.2)


def route_node(state: AgentState) -> dict:
    """Decides whether the question needs RAG, an MCP tool, or a direct answer."""
    question = state["question"]

    # Cheap deterministic override: if a ticket ID pattern is present, always route to the tool.
    if extract_ticket_id(question):
        return {"route": "tool"}

    response = _llm.invoke(
        [
            {"role": "system", "content": ROUTER_SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ]
    )
    decision = response.content.strip().lower()
    if "tool" in decision:
        route = "tool"
    elif "rag" in decision:
        route = "rag"
    else:
        route = "direct"
    return {"route": route}


def rag_node(state: AgentState) -> dict:
    """Retrieves relevant document chunks and drafts an answer grounded in them."""
    question = state["question"]
    context, sources = retrieve_context(question)

    if not context:
        return {
            "context": "",
            "sources": [],
            "answer": "I couldn't find anything relevant in the indexed documents for that question.",
        }

    prompt = RAG_ANSWER_PROMPT.format(context=context, question=question)
    response = _llm.invoke([{"role": "user", "content": prompt}])
    return {"context": context, "sources": sources, "answer": response.content}


def tool_node(state: AgentState) -> dict:
    """Calls the MCP ticket-lookup tool and summarizes the result."""
    question = state["question"]
    ticket_id = extract_ticket_id(question)

    if not ticket_id:
        return {"tool_result": None, "answer": "I couldn't find a ticket ID (e.g. T-1001) in your message."}

    tool_result = asyncio.run(call_lookup_ticket(ticket_id))
    prompt = TOOL_ANSWER_PROMPT.format(tool_result=tool_result, question=question)
    response = _llm.invoke([{"role": "user", "content": prompt}])
    return {"tool_result": tool_result, "answer": response.content}


def direct_node(state: AgentState) -> dict:
    """Handles general conversation that doesn't need retrieval or tools."""
    question = state["question"]
    prompt = DIRECT_ANSWER_PROMPT.format(question=question)
    response = _llm.invoke([{"role": "user", "content": prompt}])
    return {"answer": response.content}
