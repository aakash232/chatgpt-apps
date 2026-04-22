"""Register all MCP tools on a FastMCP instance (edit here when you add tools)."""

from mcp.server.fastmcp import FastMCP

from mcp_template.tools.flights import register_flights


def register_tools(mcp: FastMCP) -> None:
    register_flights(mcp)
