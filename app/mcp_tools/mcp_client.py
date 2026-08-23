"""
MCP client wrapper: launches the ticket-lookup MCP server as a subprocess
over stdio and calls its `lookup_ticket` tool. This is the piece that lets
the LangGraph agent reach an "external system" through a standard protocol
instead of a hand-rolled function call.
"""
import re
import shlex

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from app.config import settings

_TICKET_ID_PATTERN = re.compile(r"\bT-\d{3,6}\b", re.IGNORECASE)


def extract_ticket_id(text: str) -> str | None:
    match = _TICKET_ID_PATTERN.search(text)
    return match.group(0).upper() if match else None


async def call_lookup_ticket(ticket_id: str) -> str:
    server_params = StdioServerParameters(
        command=settings.mcp_ticket_server_command,
        args=shlex.split(settings.mcp_ticket_server_args),
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool("lookup_ticket", {"ticket_id": ticket_id})
            text_parts = [block.text for block in result.content if hasattr(block, "text")]
            return "\n".join(text_parts) if text_parts else "No result returned from tool."
