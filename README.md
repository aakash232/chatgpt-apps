# Southern Airways — ChatGPT MCP App

An MCP server that plugs into **ChatGPT Apps**. When a user asks about flights, ChatGPT calls the `get_flights` tool and renders a live flight table as an embedded widget inside the chat thread.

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
User asks ChatGPT about flights
  → ChatGPT calls get_flights tool via MCP
    → MCP server filters mock data, returns structuredContent
      → ChatGPT renders widget.html as an iframe in the chat thread
        → Widget displays a live flight table
```

---

## Layout

| Path | Role |
|------|------|
| `run.py` | Entry point — starts the HTTP server |
| `mcp_server.py` | Alternative entry (`python mcp_server.py --http`) |
| `mcp_template/server.py` | FastMCP setup, tool + widget registration |
| `mcp_template/tools/flights.py` | `get_flights` tool with typed output |
| `mcp_template/tools/registry.py` | Wire tools here when you add more |
| `mcp_template/data/flights.json` | Mock flight data |
| `mcp_template/data/widget.html` | Iframe widget rendered inside ChatGPT |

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

**2. Register it** in `mcp_template/tools/registry.py`:

```python
from mcp_template.tools.my_tool import register_my_tool

def register_tools(mcp):
    register_my_tool(mcp)
```

**3. Add a widget** at `mcp_template/data/my_widget.html`. Listen for the tool's `structuredContent`:

```javascript
window.addEventListener('message', (event) => {
  if (event.data.type === 'mcp_update' && event.data.data) {
    render(event.data.data);  // your MyResult dict
  }
});
```

**4. Register the widget** in `mcp_template/server.py` — copy the `@mcp.resource(...)` block and point it at your new HTML file.

**5. Restart** `python run.py` — done.
