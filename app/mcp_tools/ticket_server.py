"""
A minimal MCP server exposing one tool: `lookup_ticket`.

In a real deployment this would call an actual support/ticketing system
(Zendesk, Jira Service Desk, etc). Here it looks up an in-memory mock
dataset so the project is runnable without external credentials.

Run standalone for testing:
    python app/mcp_tools/ticket_server.py
The agent (app/mcp_tools/mcp_client.py) launches this automatically over
stdio using the command/args configured in .env.
"""
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("ticket-tools")

_MOCK_TICKETS = {
    "T-1001": {"status": "Open", "subject": "VPN not connecting from home network", "priority": "High"},
    "T-1002": {"status": "Resolved", "subject": "Reset password for HR portal", "priority": "Low"},
    "T-1003": {"status": "In Progress", "subject": "Laptop replacement request", "priority": "Medium"},
}


@mcp.tool()
def lookup_ticket(ticket_id: str) -> str:
    """Look up the status, subject, and priority of a support ticket by its ID (e.g. T-1001)."""
    ticket = _MOCK_TICKETS.get(ticket_id.upper())
    if not ticket:
        return f"No ticket found with ID {ticket_id}."
    return (
        f"Ticket {ticket_id.upper()}: status={ticket['status']}, "
        f"priority={ticket['priority']}, subject=\"{ticket['subject']}\""
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
