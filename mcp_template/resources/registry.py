"""Register all MCP resources on a FastMCP instance (edit here when you add widgets)."""

from mcp.server.fastmcp import FastMCP

from mcp_template.resources.flights_widget import register_flights_widget


def register_resources(mcp: FastMCP) -> None:
    register_flights_widget(mcp)
