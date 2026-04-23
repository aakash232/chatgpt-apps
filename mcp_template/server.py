"""Assemble the FastMCP server and expose stdio + HTTP entrypoints."""

from mcp.server.fastmcp import FastMCP

from mcp_template.resources.registry import register_resources
from mcp_template.tools.registry import register_tools


def build_mcp(host: str = "0.0.0.0", port: int = 8000) -> FastMCP:
    mcp = FastMCP("equipment-rentals", host=host, port=port)
    register_tools(mcp)
    register_resources(mcp)
    return mcp


def run_mcp_server() -> None:
    build_mcp().run()


def run_mcp_server_http(port: int = 2091) -> None:
    """Run the MCP server over HTTP (streamable-http) so it can be exposed via ngrok."""
    build_mcp(host="0.0.0.0", port=port).run(transport="streamable-http")
