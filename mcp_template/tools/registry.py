"""Register all MCP tools on a FastMCP instance (edit here when you add tools)."""

from mcp.server.fastmcp import FastMCP

from mcp_template.tools.equipment import register_equipment


def register_tools(mcp: FastMCP) -> None:
    register_equipment(mcp)
