# Equipment rental — ChatGPT MCP App

An MCP server for **ChatGPT Apps** with an **EquipmentShare-style** equipment rental **browse and search** demo (mock catalog). Tools use natural language search over categories, brands, power source, height/capacity, and price to drive inline widgets in the thread.

## Mock catalog demo

**Tools**

| Tool | Widget | Purpose |
|------|--------|---------|
| `list_categories` | `category_browser.html` | Categories with item counts |
| `search_equipment` | `equipment_results.html` | Free-text + structured filters; card grid |
| `get_equipment_details` | `equipment_detail.html` | Specs and daily / weekly / 4-week rates for one SKU |

**Data and code**

| Path | Role |
|------|------|
| `mcp_template/data/equipment.json` | Mock catalog |
| `mcp_template/models/equipment.py` | Pydantic result models |
| `mcp_template/utils/equipment_catalog.py` | Load, normalize, search/filter, row mapping |
| `mcp_template/tools/equipment.py` | Tool registration |
| `mcp_template/resources/equipment_widgets.py` | Three widget `ui://` resources + dev cache-bust |

**Example prompts (with the connector enabled)**

- “What equipment categories can I rent?”
- “I need a 30ft electric scissor lift for indoor work, under $200 a day”
- “Show me earthmoving: mini excavators and compact track loaders”
- “Full details and rates for sku AWP-ELSC-32N”

`list_categories` fills the browse-by-category list; `search_equipment` is the main search entry; `get_equipment_details` is for one line item after a result.

**In-widget navigation (ChatGPT host):** In `category_browser.html`, clicking a category calls `search_equipment` via `window.openai.callTool` and swaps to a results grid in the same iframe; a card then calls `get_equipment_details` for the detail view; **Back** and the host back control use `history.pushState` / `popstate`. In `equipment_results.html`, clicking a card fetches details the same way. If `callTool` is unavailable, category rows are non-drillable and search results fall back to the inline drawer hint.

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python run.py                  # starts on port 2091
python run.py --port 3000      # custom port
```

Expose it publicly:

```bash
ngrok http 2091
```

Then in ChatGPT: **Settings → Connectors → Add connector** → paste `https://<ngrok-url>/mcp`

---

## How it works

```
User asks about rental equipment
  → ChatGPT calls list_categories / search_equipment / get_equipment_details via MCP
    → Server returns structuredContent
      → ChatGPT renders the linked HTML widget in the thread
```

---

## Layout

| Path | Role |
|------|------|
| `run.py` | Entry point — starts the HTTP server |
| `mcp_server.py` | Alternative entry (`python mcp_server.py --http`) |
| `mcp_template/server.py` | FastMCP setup, tool + widget registration |
| `mcp_template/tools/equipment.py` | `list_categories`, `search_equipment`, `get_equipment_details` |
| `mcp_template/tools/registry.py` | Wire tools when you add more |
| `mcp_template/data/equipment.json` | Mock equipment catalog |
| `mcp_template/data/category_browser.html` | Category list widget |
| `mcp_template/data/equipment_results.html` | Search results (cards) |
| `mcp_template/data/equipment_detail.html` | Detail + 3-tier rates |

---

## ChatGPT Apps compatibility checklist

| Requirement | Status |
|-------------|--------|
| `streamable-http` transport over HTTPS | ✓ |
| Tool annotations (`readOnlyHint`, `destructiveHint`, `openWorldHint`) | ✓ |
| Typed Pydantic return → `structuredContent` | ✓ |
| Widget resource with MIME `text/html;profile=mcp-app` | ✓ |
| Widget linked via `_meta.ui.resourceUri` on the tool | ✓ |

---

## Adding a new tool

**1. Define it** in `mcp_template/tools/my_tool.py`:

```python
from pydantic import BaseModel
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

class MyResult(BaseModel):
    items: list[dict]
    count: int

def register_my_tool(mcp: FastMCP) -> None:
    @mcp.tool(
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False),
        structured_output=True,
        meta={"ui": {"resourceUri": "ui://widget/my_widget.html"}},
    )
    def my_tool(query: str) -> MyResult:
        """Describe what this does — ChatGPT reads this to decide when to call it."""
        return MyResult(items=[...], count=0)
```

**2. Register it** in `mcp_template/tools/registry.py`.

**3. Add a widget** under `mcp_template/data/`. Listen for the tool's `structuredContent`.

**4. Register the widget** in `mcp_template/resources/` (see `equipment_widgets.py`).

**5. Restart** `python run.py`.
