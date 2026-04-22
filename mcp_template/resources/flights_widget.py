"""Flights iframe widget — rendered inside ChatGPT Apps."""

import os
import time
from pathlib import Path

from mcp.server.fastmcp import FastMCP

_HTML_PATH = Path(__file__).resolve().parents[1] / "data" / "widget.html"
_MIME = "text/html;profile=mcp-app"

# In dev mode, append a timestamp to the URI so ChatGPT never serves a cached widget.
# Set DEV_MODE=false (or remove) before a real demo to stabilise the URI.
_DEV_MODE = os.getenv("DEV_MODE", "true").lower() != "false"
_CACHE_BUSTER = str(int(time.time())) if _DEV_MODE else "1"

WIDGET_URI = f"ui://widget/flights.html?v={_CACHE_BUSTER}"


def register_flights_widget(mcp: FastMCP) -> None:
    @mcp.resource(
        uri=WIDGET_URI,
        name="flights-widget",
        title="Flights Widget",
        mime_type=_MIME,
        meta={
            "ui": {
                "prefersBorder": True,
                "domain": "https://southern-airways-demo.example.com",
                "csp": {
                    "connectDomains": [],
                    "resourceDomains": [],
                },
            }
        },
    )
    def flights_widget() -> str:
        # Read fresh from disk on every request — picks up widget.html edits instantly.
        return _HTML_PATH.read_text(encoding="utf-8")
