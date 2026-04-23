"""Register all MCP resources on a FastMCP instance (edit here when you add widgets)."""

from mcp.server.fastmcp import FastMCP

from mcp_template.resources.equipment_widgets import register_equipment_widgets


def register_resources(mcp: FastMCP) -> None:
    register_equipment_widgets(mcp)
