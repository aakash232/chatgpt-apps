"""Equipment rental browse widgets — rendered inside ChatGPT Apps."""

import os
import time
from pathlib import Path

from mcp.server.fastmcp import FastMCP

_BASE = Path(__file__).resolve().parents[1] / "data"
_MIME = "text/html;profile=mcp-app"

_DEV_MODE = os.getenv("DEV_MODE", "true").lower() != "false"
_CACHE_BUSTER = str(int(time.time())) if _DEV_MODE else "1"

CATEGORY_WIDGET_URI = f"ui://widget/eqs/category_browser.html?v={_CACHE_BUSTER}"
RESULTS_WIDGET_URI = f"ui://widget/eqs/equipment_results.html?v={_CACHE_BUSTER}"
DETAIL_WIDGET_URI = f"ui://widget/eqs/equipment_detail.html?v={_CACHE_BUSTER}"

_CSP = {
    "connectDomains": ["https://picsum.photos"],
    "resourceDomains": ["https://picsum.photos"],
}

_EQS_DOMAIN = "https://equipment-rental-demo.example.com"

_WIDGET_UI_META = {
    "prefersBorder": True,
    "domain": _EQS_DOMAIN,
    "csp": _CSP,
}


def register_equipment_widgets(mcp: FastMCP) -> None:
    @mcp.resource(
        uri=CATEGORY_WIDGET_URI,
        name="eqs-category-browser",
        title="EQS — Browse by category",
        mime_type=_MIME,
        meta={"ui": {**_WIDGET_UI_META}},
    )
    def category_browser_widget() -> str:
        return (_BASE / "category_browser.html").read_text(encoding="utf-8")

    @mcp.resource(
        uri=RESULTS_WIDGET_URI,
        name="eqs-equipment-results",
        title="EQS — Equipment search",
        mime_type=_MIME,
        meta={"ui": {**_WIDGET_UI_META}},
    )
    def equipment_results_widget() -> str:
        return (_BASE / "equipment_results.html").read_text(encoding="utf-8")

    @mcp.resource(
        uri=DETAIL_WIDGET_URI,
        name="eqs-equipment-detail",
        title="EQS — Equipment details",
        mime_type=_MIME,
        meta={"ui": {**_WIDGET_UI_META}},
    )
    def equipment_detail_widget() -> str:
        return (_BASE / "equipment_detail.html").read_text(encoding="utf-8")
