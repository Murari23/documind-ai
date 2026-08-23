"""
Builds the LangGraph workflow:

    START -> route -> (rag | tool | direct) -> END

`route` inspects the question and decides which downstream node handles it.
Each downstream node fills in `answer` (and `sources`/`tool_result` where
relevant), then the graph ends and the API layer serializes the state.
"""
from langgraph.graph import StateGraph, END

from app.agent.state import AgentState
from app.agent.nodes import route_node, rag_node, tool_node, direct_node


def _select_route(state: AgentState) -> str:
    return state["route"]


def build_agent_graph():
    graph = StateGraph(AgentState)

    graph.add_node("route", route_node)
    graph.add_node("rag", rag_node)
    graph.add_node("tool", tool_node)
    graph.add_node("direct", direct_node)

    graph.set_entry_point("route")

    graph.add_conditional_edges(
        "route",
        _select_route,
        {"rag": "rag", "tool": "tool", "direct": "direct"},
    )

    graph.add_edge("rag", END)
    graph.add_edge("tool", END)
    graph.add_edge("direct", END)

    return graph.compile()


# Compiled once at import time and reused across requests.
agent_graph = build_agent_graph()
