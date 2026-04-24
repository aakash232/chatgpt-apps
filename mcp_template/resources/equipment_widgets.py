"""Equipment rental widget — single SPA, one MCP resource."""

import os
import time
from pathlib import Path

from mcp.server.fastmcp import FastMCP

_WEB_DIST = Path(__file__).resolve().parents[1] / "web" / "dist"
_MIME = "text/html;profile=mcp-app"

_DEV_MODE = os.getenv("DEV_MODE", "true").lower() != "false"
_CACHE_BUSTER = str(int(time.time())) if _DEV_MODE else "1"

# Single URI shared by all equipment tools so ChatGPT updates the widget
# in-place rather than spawning a new iframe on each tool call.
WIDGET_URI = f"ui://widget/eqs/app.html?v={_CACHE_BUSTER}"

_CSP = {
    "connectDomains": [
        "https://cdn.prod.website-files.com",
        "https://catalog-assets.rental.equipmentshare.com",
    ],
    "resourceDomains": [
        "https://cdn.prod.website-files.com",
        "https://catalog-assets.rental.equipmentshare.com",
    ],
}

_WIDGET_UI_META = {
    "prefersBorder": True,
    "domain": "https://equipment-rental-demo.example.com",
    "csp": _CSP,
}


def register_equipment_widgets(mcp: FastMCP) -> None:
    @mcp.resource(
        uri=WIDGET_URI,
        name="eqs-app",
        title="EquipmentShare App",
        mime_type=_MIME,
        meta={"ui": {**_WIDGET_UI_META}},
    )
    def eqs_widget() -> str:
        return (_WEB_DIST / "index.html").read_text(encoding="utf-8")
