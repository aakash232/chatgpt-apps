"""
ASGI entry point — lets uvicorn --reload watch for code changes.

  uvicorn asgi:app --reload --port 2091
"""

from mcp_template.server import build_mcp

app = build_mcp(host="0.0.0.0", port=2091).streamable_http_app()
