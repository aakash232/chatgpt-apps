"""Register all MCP tools on a FastMCP instance (edit here when you add tools)."""

from mcp.server.fastmcp import FastMCP

from mcp_template.tools.flight_details import register_flight_details
from mcp_template.tools.flights import register_flights
from mcp_template.tools.seat_map import register_seat_map


def register_tools(mcp: FastMCP) -> None:
    register_flights(mcp)
    register_flight_details(mcp)
    register_seat_map(mcp)
