"""
MCP server entry: `python mcp_server.py`
    Spawns the MCP server as a subprocess (same interpreter, package module).

Usage:
    python mcp_server.py            # stdio (used by Streamlit app)
    python mcp_server.py --http     # HTTP on port 2091 (expose via ngrok)
    python mcp_server.py --http --port 3000  # custom port
"""

import argparse

from mcp_template.server import run_mcp_server, run_mcp_server_http

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--http", action="store_true", help="Run over HTTP instead of stdio")
    parser.add_argument("--port", type=int, default=2091, help="HTTP port (default: 2091)")
    args = parser.parse_args()

    if args.http:
        print(f"Starting MCP HTTP server on http://0.0.0.0:{args.port}/mcp")
        run_mcp_server_http(port=args.port)
    else:
        run_mcp_server()
