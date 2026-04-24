# Engineering notes — lessons from building this repo

Use this file **and** a personal **Google Doc** (or team wiki) as **running notes** while you debug: exact cwd, connector URL, one-line “what I thought vs what happened,” open questions. *“If you haven’t already, create a Google Doc where you keep running notes and questions on topics like this—so you don’t forget nit-picky issues, and we can later turn raw notes into documentation and training.”* That is how we stay productive as a company—we do not lose nit-picky issues in Slack scrollback, and raw notes later become **documentation / onboarding / training** topics someone can actually schedule.

The goal here is **not** vanilla “how to build X” (official MCP, Apps SDK, and Streamlit docs cover that). It is **what went wrong for us**, **what we assumed incorrectly**, **gotchas**, and **what actually fixed it**—often absent from marketing-grade tutorials.

The **main `README.md`** describes the *current* product (how to run, layout, ChatGPT checklist). This file is the *why we tripped* log. **Chat transcripts + terminal output are the goldmine**; the git tree keeps moving, but failure patterns repeat. When the repo evolves again, add a **dated subsection** at the bottom rather than rewriting history.

Sections **7–11** below are distilled from an **Apr 2026** thread on this repo: widget loading bug, URI vs resource wiring, Claude vs ChatGPT expectations, a **principal** “native app vs ChatGPT UI” framing, and multi-step widget + `tools/call` / `ui/message` gotchas—so we do not re-learn those only from stale blog posts.

Section **12** is from a **later Apr 2026** thread: **in-widget client routing** (`react-router-dom` in the MCP HTML/React bundle)—symptoms looked like “links do nothing” or “one flight opens, back to list, then other rows never navigate.” Official tutorials rarely cover **host replays + History API inside blob/sandbox documents**.

---

## 1. “It works in the doc” but fails in the terminal

**What went wrong:** `streamlit run app.py` failed with `File does not exist: app.py`.

**Why:** Two separate failure modes showed up in practice:

1. **Wrong working directory** — Streamlit resolves `app.py` relative to the shell’s cwd. Running from a parent folder, a subfolder, or another clone path makes the file “vanish” even though it exists in git.
2. **Refactor drift** — After moving logic into `mcp_template/`, it was easy to delete or forget the thin root `app.py` launcher. Docs still said `streamlit run app.py`, so anyone following the README hit a hard error.

**How we fixed / mitigated:**

- README explicitly says: `cd` to the directory that **contains** `app.py` and `mcp_template/` before running.
- Keep **thin root entry scripts** (`app.py`, `mcp_server.py`, or today’s `run.py`) as part of the “release checklist” whenever the tree changes—treat them like API surface area.

**Takeaway for the team:** Any command that takes a bare filename should be documented with **full context**: repo root, venv activated, and what must exist on disk. Prefer one canonical entry (`python run.py` for the current stack) and mention alternatives only if we test them on every release.

---

## 2. Template code that pretends to be generic but encodes one domain

**What went wrong:** The first Streamlit + tool loop used names and JSON assumptions tied to flights (`flight_data`, parsing only the `"flights"` key). That was fine for one demo but bad for a **company template**: the next project copy-pastes the same bugs (wrong variable names, wrong JSON shape expectations).

**How we fixed it:**

- Session/UI state used a **neutral key** (e.g. tabular preview attached to assistant messages) instead of `flight_data`.
- Tabular preview logic avoided a hard-coded JSON key: prefer “first list of objects in the payload” or drop table preview entirely and let the model speak from raw tool strings.

**Takeaway:** For internal templates, add a one-line comment or lint rule in review: **“No domain nouns in shared UI/session keys unless behind config.”**

---

## 3. `__init__.py` vs `__main__.py` vs a `registry` module

**What went wrong:** Desire to remove “unnecessary” `__init__.py` files collided with how Python discovers packages and entrypoints.

**Clarification (easy to mix up):**

| File | Role |
|------|------|
| `__init__.py` | Often only re-exports; **can** be removed if you import from concrete modules (`config/model_config.py`, `ui/streamlit_app.py`) and accept namespace-package behavior. Removing it is **not** double effort for imports if you stop re-exporting from package roots. |
| `__main__.py` | **Required** for `python -m mcp_template` to work as a module entry. This is **not** the same as trimming `__init__.py`. |
| `tools/registry.py` (pattern) | Single place to register tools **without** using `tools/__init__.py` as a junk drawer of side-effect imports. |

**Takeaway:** When simplifying package layout, **rename the conversation**: “remove redundant re-export inits” ≠ “remove all special files under the package.” Keep `__main__.py` (or document that the only supported entry is `python run.py`).

---

## 4. MCP client spawning the server

**Observation:** Spawning MCP via `sys.executable` + `-m mcp_template` is more portable than hard-coding `python` and a path to `mcp_server.py`, especially across machines and venvs.

**Takeaway:** Subprocess launch lines belong in **one module** (e.g. MCP bridge) with a comment that changing install layout requires updating that single place.

---

## 5. Repo evolution: same name, different “main story”

**What happened over time:** The project started as a **Streamlit + stdio MCP** demo, then shifted toward **ChatGPT Apps**: HTTP transport (`streamable-http`), ngrok, typed tool outputs, `structuredContent`, HTML widgets (`widget.html`), and `run.py` as the primary entry.

**Risk:** New teammates read an old mental model (“just Streamlit + local MCP”) while the README and code are already on the next stack.

**Mitigation:**

- README “Quick start” should always show the **one** path we ship (today: `python run.py` + ngrok + connector URL).
- This `LEARNINGS.md` keeps a **short history** so “why is there still `mcp_template/`?” has an answer.

---

## 6. ChatGPT Apps / MCP UI — “decoupled render tool” never ran *(Apr 2026 debug thread)*

**Symptom:** The MCP server registered a dedicated **`render_*`** tool with `openai/outputTemplate` / `ui.resourceUri`, plus separate **data** tools (`get_flights`, `get_seats`) with no template—exactly the [decoupled pattern](https://developers.openai.com/apps-sdk/build/chatgpt-ui) OpenAI recommends. In ChatGPT, **`get_flights` ran but the widget tool never did**, so no iframe / no Southern Airways UI.

**Wrong mental model we had:** “Docs say keep layers separate, so the platform will call the render layer for me.” **That is false.** Decoupling only splits **metadata** (which tools attach the widget template) and **payloads**; it does **not** add a hidden orchestrator. **Only** (a) the **model** choosing a second tool call, or (b) **already-mounted** widget code calling `tools/call`, will invoke that render tool. If the model treats `get_flights` as a complete answer—prose summary from `structuredContent`—it often **stops after one tool** and the UI path never fires.

**First fix we tried:** Aggressive tool **descriptions** (“MUST call `render_southern_widget` after `get_flights` in the same turn,” etc.). **Limitation:** Model behavior is not a spec; instructions help but are **not deterministic**, especially under latency / cost pressure. Still worth doing, but do not treat docstrings as a guarantee.

**Second design response (reliability over strict decoupling):** Put **`openai/outputTemplate`** (and `ui.resourceUri`) on the tool that **always** runs on the user’s happy path—e.g. **`get_flights`**—so **one successful tool call** mounts the widget. Keep a separate render tool **without** a second template if the model still chains calls, to avoid **double mount / flicker**. Tradeoff: you may remount more often than the “pure” decoupled ideal; for demos and predictable UX that tradeoff is often correct.

**Gotchas checklist for next ChatGPT App:**

| Topic | Note |
|--------|------|
| Who mounts the iframe? | Whatever tool(s) the host associates with **`openai/outputTemplate`** / widget resource metadata—not “every tool,” not “automatic after data.” |
| Doc vs runtime | Re-read **your** exported tool descriptor in the MCP inspector / logs after deploy; FastMCP’s `meta=` must surface as the host expects. |
| After server change | **Reconnect / refresh** the connector in ChatGPT; stale tool metadata wastes hours. |
| GPT App instructions | For anything orchestration-sensitive, add **one sentence in the app’s developer instructions** as backup—not only Python docstrings. |
| Two templates | Two tools both declaring the same output template can mean **two mounts** if the model dutifully calls both. |

**Repo note:** This tree may later **simplify** (e.g. single `get_flights` + inlined `widget.html`, fewer tools). The lesson above is still valid whenever you reintroduce **split data vs render** tools—re-verify `mcp_template/tools/` and `README.md` against what you ship.

---

## 7. Widget stuck on “Loading…” — wrong `postMessage` shape *(same thread, fixed against official UI doc)*

**Symptom:** `widget.html` showed the default “Loading flights…” forever while the **model’s text answer** already listed flights. Felt like “ChatGPT ignored our data” or “the iframe is broken.”

**Wrong assumption:** Tutorials / older snippets listen for `{ type: 'mcp_update', data: … }`. That is **not** what current ChatGPT + **MCP Apps bridge** use.

**What actually works:** JSON-RPC **2.0** over `postMessage` from the **parent** only:

- Tool results → `method: "ui/notifications/tool-result"`, payload in **`params.structuredContent`** (plus optional `content`).
- Always guard with `event.source !== window.parent` so random messages do not spoof the UI.

**Second half of the same bug:** Initial paint. The host may inject **`window.openai.toolOutput`** before any `message` event. Listen for **`openai:set_globals`** and run the same `render()` path on init; otherwise you stay on loading until a *second* update.

**Source of truth we used:** [Build your ChatGPT UI](https://developers.openai.com/apps-sdk/build/chatgpt-ui) (MCP Apps bridge section).

**Takeaway:** When the widget “does nothing,” **log `event.data` once** (dev only) and compare keys to the doc—do not cargo-cult `mcp_update`.

---

## 8. “Where did this random blue box come from?” — not random; two halves must agree

**Symptom:** A branded card appeared in-thread; sometimes it never updated from loading.

**Reality:** The box is the **declared widget**. The **tool** advertises it via `_meta` / `meta` → `ui.resourceUri` (here: dynamic `WIDGET_URI` in `get_flights`). The **server** must **register** an `@mcp.resource` (or equivalent) whose **`uri` matches that string exactly** and returns HTML with MIME `text/html;profile=mcp-app`. The tool does **not** embed HTML inline—it only points at a URI.

**Extra gotcha we added for dev:** [`mcp_template/resources/flights_widget.py`](mcp_template/resources/flights_widget.py) can append a **query cache-buster** to the widget URI when `DEV_MODE` is on (`WIDGET_URI = ui://…?v=timestamp`). That forces ChatGPT to stop serving a **stale cached widget** after local edits—but **`get_flights`’s `resourceUri` and the `@mcp.resource` uri must stay identical** (same constant). If they drift, you get missing UI or old JS forever.

**Takeaway:** “Loading forever” is sometimes **protocol** (section 7) and sometimes **URI / resource / cache** (this section). Check both before blaming the model.

---

## 9. “Same as MCP on Claude?” — yes, with ChatGPT-specific expectations

**What we clarified for ourselves:** MCP is one protocol; **ChatGPT Apps** is one client with extra product rules: remote **HTTPS** + `streamable-http`, **structured tool results** feeding the iframe, **`ToolAnnotations`** as *hints* (not a security boundary), optional **`window.openai`** helpers, CSP/domain metadata on resources.

**Gotcha:** Assuming Claude Desktop behavior (e.g. stdio-only, no widget) maps 1:1 to ChatGPT leads to surprise when **only** this host cares about `resourceUri`, bridge methods, or review-time UI guidelines.

---

## 10. Principal question: “How limited is the UI vs a full Southwest-style native app?”

**Framing we used:** Inside the iframe you can ship **essentially a small web app** (vanilla, React bundle, maps, charts) and negotiate **inline / fullscreen / PiP** via host APIs—but you **do not own** the shell (composer, app chrome, fonts-by-policy), you live in a **sandbox** (CSP, no trusted cookies), and you **do not get** native-only capabilities (push, Wallet, background/offline, OS biometrics, etc.). “Highly limited” in leadership language usually means **product + review constraints**, not “you can only use `<table>`.”

**Takeaway:** Pitch: **conversational + transactional core in ChatGPT**; **native app** for persistence, notifications, and OS integrations—not a 1:1 port of every screen.

---

## 11. Multi-step demo: list → details → seat map + `ui/message` *(in-widget `tools/call`)*

**Goal:** Prove **three** bridge patterns in one demo: receive `tool-result`, call **`tools/call`** from the UI for follow-up data, send **`ui/message`** so the transcript continues after a seat pick.

**Gotchas we hit or avoided:**

- **Two `window.addEventListener('message', …)` handlers** fought each other (RPC responses vs `tool-result`). **Merge** into one listener: resolve `pendingRpc` by `id` first, then handle `method === 'ui/notifications/tool-result'`.
- **`window.openai.callTool`** when present is simpler than hand-rolling JSON-RPC; still implement **`tools/call` + `id`** fallback and **`unwrapResult`**—hosts may nest `structuredContent` differently.
- **Seat map layout:** one CSS grid with a **spacer column** for the aisle; easy to break row/column alignment if header row and data rows use different column counts.

**Takeaway:** Treat in-widget tool calls like **mini API clients**: timeouts, one listener, normalize response shape once.

---

## 12. In-widget routing: `BrowserRouter` vs reality, then host `navigate` fighting the user *(Apr 2026)*

**Context:** Southern Airways demo used `react-router-dom` with `<Link>` from a list to `/flight/:number` (and back). Locally or in a “normal” origin this feels trivial. In **ChatGPT Apps / MCP**, the widget is often **inlined HTML + bundled JS** served as a **resource** (`text/html;profile=mcp-app`), running in an **iframe** whose document URL is frequently **`blob:`** or otherwise **not a stable https path**. That is a different beast from `vite dev` on `localhost`.

### 12a. Symptom: clicks on rows do not change the screen (“routing broken”)

**Wrong assumption:** “React Router `BrowserRouter` + `<Link to="/flight/…">` is standard; if it fails, our `Route` table must be wrong.”

**What was actually going on:** **`BrowserRouter` is path + History API–driven.** In embedded / blob / opaque-document contexts, **pathname updates are unreliable or ignored** for routing purposes even though React still renders. **Hash-based routing** (`HashRouter`, URLs like `#/flight/SA102`) tracks **`location.hash`**, which the host and document model still mutate predictably in many iframe setups.

**What we changed (directionally):** Prefer **`HashRouter`** over **`BrowserRouter`** for this class of widget unless we have proven a stable same-origin path for the iframe (we usually do not).

**Honest status:** Even after switching to hash routing, **routing was still not “fully solved” in every host scenario** in the same thread—treat **“routing works in ChatGPT”** as a **checkbox to re-verify** after host, CSP, or bundle changes, not a one-time fix.

### 12b. Symptom: first flight opens once; after **Back**, tapping **other** flights does nothing (or always snaps to the first)

**Wrong assumption:** “`<Link>` is broken” or “list remount dropped handlers.”

**What was actually going on:** A **`Bootstrap`-style effect** subscribed to **`onOpenAiGlobals`** and **`onToolResult`** and, whenever `toolOutput` contained a **`view` string**, called **`navigate(...)`** to mirror host state (`list` → `/`, `detail` → `/flight/:selected`, etc.). The host **re-delivers the same `toolOutput` repeatedly** (hydration, focus, reconnect, duplicate notifications). If that payload still says e.g. **`view: "detail"`** and **`selected_flight_number: "SA101"`**, every replay runs **`navigate('/flight/SA101')` again**—**racing or overriding** the user’s choice to open **SA102** or to return to the list. From the user’s perspective: **navigation “won” once” then stopped working.**

**What we changed (directionally):** Keep **updating React state** from the host (`setPayload` / merge) as needed, but **only call host-driven `navigate` when the routing-relevant slice of `toolOutput` actually changes**—e.g. a stable fingerprint: `view` + `selected_flight_number` + ordered `flight_number` list (cheap JSON-ish key). **Identical replay → do not re-navigate.** That stops stale globals from **fighting in-widget navigation**.

**Design tension to remember:** You are mixing **two sources of truth** for “which screen”:

| Source | Risk |
|--------|------|
| Host `toolOutput` | Drives transcript + model; may **lag** user clicks or **repeat** forever. |
| User clicks / hash | Fast and correct for UX; must not be **clobbered** by identical host replays. |

If product requirements later demand **strict** “UI always mirrors latest tool output,” you need an explicit rule: e.g. **bump a version** in structured content, or **clear** `selected_flight_number` when the model intends “list only,” or sync **widget state** back to the host—**not** blind `navigate` on every global.

### 12c. Debugging checklist (next time routing feels “random”)

- Confirm **hash vs path** in the iframe address bar / devtools `location` (blob + path is a red flag for `BrowserRouter`).
- Log **order**: user `navigate` → then does a **parent `postMessage`** or **`openai:set_globals`** immediately overwrite?
- Temporarily **disable** host→router sync; if clicks work, the bug is **replay / duplicate apply**, not `Link`.
- After **any** dedupe logic: new model turn with **same** flight as before should still work—avoid deduping so aggressively that **legitimate** updates never route (fingerprint must include fields the model actually changes when intent changes).

### 12d. Takeaway for the team

**Embedded ChatGPT widgets are not a normal SPA deploy.** Assume **History pathname is hostile** until proven otherwise; assume **`toolOutput` will be replayed** and must not **unconditionally** drive `navigate`. **Chat transcripts** (exact symptom sequence: first open, back, second row) short-circuit debugging here—generic React Router docs will not mention host globals.

---

## 15. ChatGPT Enterprise: app vanishes from Apps panel + widget cache-bust workflow *(Apr 2026)*

### 15a. "My app disappeared" — Enterprise account vs personal connector

**Symptom:** App ("Eliza Flights") was visible in the Apps panel under a personal/Gmail ChatGPT account. After switching to the company's ChatGPT **Enterprise** workspace, the app no longer appeared in `Settings → Apps`. The Gmail GPT integration also vanished at the same time.

**Wrong assumption:** "The app is gone / broken / deleted."

**What was actually happening:** The app was still **fully functional and connected**. Proof: the connector appeared at the bottom of the chat input, and the ChatGPT backend API (`/backend-api/apps/sources_dropdown`) returned the active link with a `created_at` timestamp for today. The **Apps management UI panel** in Enterprise simply does not surface connectors that are:

- `"developer_type": "UNTRUSTED"` — i.e. self-created, not org-approved
- `"distribution_channel": "INDIVIDUAL"` — i.e. added by a single user, not pushed by an admin
- `"is_discoverable_app": false` — i.e. not published to the org app directory

**Root cause:** ChatGPT Enterprise admins control what appears in the Apps UI. Personal/individual MCP connectors are hidden from the panel even though they remain active under the hood. This is a **product/permission layer**, not a bug in the connector.

**How to confirm app is still alive:** Hit `https://chatgpt.com/backend-api/apps/sources_dropdown` (while logged into the Enterprise account in the browser) and look for your connector by name or `asdk_app_*` ID. If `active_link` exists, the connector is live.

**Gmail GPT / personal GPTs vanishing:** Same root cause — personal GPTs and integrations created in a consumer account do not carry over to an Enterprise workspace unless the org admin explicitly approves or installs them.

**What to do if you need it in the panel:** Ask your OpenAI Enterprise admin to approve the custom MCP connector at the org level. Until then, you can still use it from the chat input directly.

---

### 15b. Widget cache-bust: the refresh button that doesn't exist

**Symptom:** After editing `widget.html` (HTML/CSS/JS), ChatGPT keeps serving the old version. There is no "Refresh app" button in the Apps panel (and the panel doesn't even show the connector in Enterprise — see 15a).

**Wrong assumption:** "If I re-prompt, the widget will pick up my changes."

**What ChatGPT actually does:** It caches the resource by **URI**. As long as `ui://widget/flights.html?v=<X>` resolves to the same string, ChatGPT will not re-fetch it. Reprompting reuses the cached payload.

**The cache-bust mechanism already in the codebase:**

`mcp_template/resources/flights_widget.py` computes `_CACHE_BUSTER = str(int(time.time()))` **once at module load**. This appends a fresh timestamp to the URI on every **server restart**, making the URI change and forcing ChatGPT to re-fetch.

```
WIDGET_URI = f"ui://widget/flights.html?v={_CACHE_BUSTER}"
```

**The workaround: restart your MCP server.** A restart generates a new timestamp → new URI → ChatGPT sees an unknown resource → fetches fresh HTML. This is the fastest loop for `widget.html` edits:

1. Edit `widget.html`
2. `Ctrl+C` the server → `python run.py` (or however you start it)
3. Re-prompt in ChatGPT

**The hidden gotcha:** `get_flights` (or whichever tool mounts the widget) must reference the **same `WIDGET_URI` constant** as the `@mcp.resource` registration. If you ever hard-code the URI string in two places and they drift after a restart, you get either a missing widget or a perpetually stale one. Keep them tied to the single constant.

**Better dev-cycle option (if restarts are too slow):** Expose a `refresh_widget` MCP tool that calls a `bump_version()` function which mutates an in-memory counter. Ask GPT "refresh the widget" → it calls the tool → URI changes → next widget mount fetches fresh HTML. No server restart needed.

**Option you should NOT rely on:** Changing `Cache-Control` HTTP headers on the MCP server. ChatGPT's resource cache key is the URI string, not HTTP cache semantics — header changes have no observable effect on the client-side widget cache.

**Takeaway checklist for next widget edit:**

| Situation | Action |
|-----------|--------|
| Quick HTML tweak in dev | Restart server (`DEV_MODE=true` already in env) |
| Want to avoid restarts | Add a `refresh_widget` tool that bumps version in memory |
| URI and resource drift | Search for `WIDGET_URI` references; they must all point to the same constant |
| "Is my app still connected?" | Check `/backend-api/apps/sources_dropdown` in the browser, look for `active_link` |
| Enterprise Apps panel empty | It's a display filter, not deletion — use the API check above |

---

## 16. Final routing solution: ditch the router entirely — use a view stack *(Apr 2026)*

**Context:** Section 12 documented the pain: `BrowserRouter` breaks in blob/sandboxed iframes, `HashRouter` is better but still has replay-fights between the host and the user. After trying both, we landed on a simpler architecture that has **no router at all**.

**The solution: React state as a view stack.**

```
useWidgetState()  (mcp_template/web/src/hooks/useOpenAI.ts)
  └── stack: View[]          ← push/pop, no URL involved
  └── isNavigating: useRef   ← mutex: blocks host replays during user-click
  └── navigate(tool, args)   ← user click → callTool() → push result
  └── handleMessage          ← GPT-driven: tool-result postMessage → replace stack (if not navigating)
  └── handleSetGlobals       ← GPT-driven: openai:set_globals init → replace stack (if not navigating)

NavigationContext.tsx
  └── thin React context wrapper — exposes { current, canGoBack, navigate, back } to all views

App.tsx → useNavigation() → renders current view
```

**Why this beats HashRouter for this class of widget:**

| Concern | HashRouter | View Stack |
|---------|-----------|------------|
| Blob / opaque iframe URL | Hash updates work but host can still replay navigate | No URL mutation ever — immune |
| Host replay race | Need fingerprint dedupe (section 12b) | `isNavigating` mutex — one flag, zero URL side-effects |
| Back navigation | `history.back()` — host may intercept | `pop()` — pure React state, always works |
| URL sharing / deep links | Possible via hash | Not applicable (widget = transient, not bookmarked) |
| Bundle complexity | `react-router-dom` dep + Route table | ~60 lines in one hook |

**The `isNavigating` mutex — the key insight:**

`isNavigating` is a `useRef` (not state, so it never triggers a re-render). It is set to `true` the moment a user click fires `navigate()` and cleared in `finally`. While it is `true`, both `handleMessage` and `handleSetGlobals` are **early-returned** — the host cannot overwrite a user-initiated transition with a stale replay.

```ts
const navigate = async (toolName, args) => {
  if (!window.openai?.callTool || isNavigating.current) return;
  isNavigating.current = true;          // lock
  try {
    const res = await window.openai.callTool(toolName, args);
    const view = detectView(res?.structuredContent);
    if (view) push(view);
  } catch { /* stay on current view */ }
  finally { isNavigating.current = false; }  // unlock
};
```

**Scale / reuse checklist for future projects:**

1. Copy `useWidgetState` + `NavigationContext` verbatim — they are domain-agnostic.
2. Update `detectView()` for the new tool output shapes (the only domain-specific part).
3. Add a view type + component per screen — no route table, no path strings.
4. If you need a "breadcrumb" (current depth), `stack.length` is sufficient.
5. `canGoBack` (stack.length > 1) drives Back button visibility — no router history needed.

**What this does NOT solve:**

- **Deep links / shareable URLs** — there is no URL. For ChatGPT widgets this is correct (user can't copy an iframe URL anyway); for a standalone SPA deploy you'd want real routing.
- **Scroll restoration** — you manage this yourself on push/pop if needed.
- **Parallel views / tabs** — the stack is a single linear path. For branching navigation you'd extend to a tree; for now YAGNI.

**Files that implement this pattern:**
- `mcp_template/web/src/hooks/useOpenAI.ts` — `useWidgetState()`
- `mcp_template/web/src/context/NavigationContext.tsx` — context wrapper
- `mcp_template/web/src/App.tsx` — renders `current` view, no router

**Takeaway:** For any MCP widget that runs in a ChatGPT-hosted iframe, **do not install a router**. A view stack + one mutex ref is the complete, portable solution. Copy the three files above as the navigation starter kit for every new project.

---

## 17. Single-URI SPA: fix the dual-render / iframe-reload glitch *(Apr 2026)*

**Symptom:** Clicking a card called `window.openai.callTool('get_equipment_details', …)`. ChatGPT **both** rendered a new `equipment_detail.html` iframe in the chat **and** resolved the JS promise in the existing widget. The in-widget handler fired on a page that was simultaneously being replaced. Going Back left the results widget in a dead JS context — further clicks did nothing.

**Root cause:** Each tool declared its own `resourceUri`. When a widget calls `callTool` on a tool with a **different** URI, ChatGPT spawns a new iframe for that URI. The promise still resolves in the old iframe, which may already be unloaded.

**Fix:** Point **all** tools at the **same** `WIDGET_URI`. ChatGPT then updates the existing widget in-place rather than spawning a new one. The React view-stack (`useWidgetState`, §16) handles navigation internally — no iframe reload, no lost state.

```python
# All three tools share one constant
meta={"ui": {"resourceUri": WIDGET_URI}}
```

**Takeaway:** If two tools share a widget, they must share a URI. One URI = one iframe = no reload race.

---

## 18. window.openai API takes objects, not primitives *(Apr 2026)*

All ChatGPT bridge methods use **object arguments**, not plain strings:

```js
// WRONG                                    // CORRECT
requestDisplayMode('fullscreen')            requestDisplayMode({ mode: 'fullscreen' })
sendFollowUpMessage('some text')            sendFollowUpMessage({ prompt: 'some text' })
```

**Pattern:** When a bridge method does nothing silently, check the arg shape first. The SDK is consistent — every method takes a named-property object.

**Type declarations to copy:**
```ts
requestDisplayMode?: (opts: { mode: string }) => Promise<void>;
sendFollowUpMessage?: (opts: { prompt: string }) => Promise<void>;
```

---

## 19. sendFollowUpMessage: three wrong attempts before the right signature *(Apr 2026)*

**Attempt 1 — string arg, hidden behind existence check:**
```js
if (!window.openai?.sendFollowUpMessage) return null  // button vanished silently
window.openai.sendFollowUpMessage(message)             // wrong arg shape — silent fail
```
The existence check caused the button to disappear before the host injected the method. Even when it rendered, the string arg was silently ignored.

**Attempt 2 — raw postMessage:**
```js
window.parent.postMessage({ jsonrpc:'2.0', method:'ui/message', params:{role:'user', content:[{type:'text',text}]} }, '*')
```
Logs confirmed the message reached the host (both `parent` and `top` received it), but ChatGPT silently discarded it — likely requires session context that only `window.openai` wrappers carry.

**Attempt 3 — correct:**
```js
await window.openai.sendFollowUpMessage({ prompt: text })
```

**Debugging sequence that worked:**
1. Add `console.log('[openai bridge] keys =', Object.keys(window.openai))` in a `useEffect` on mount — reveals the full method list injected at runtime.
2. Log the payload before postMessage to confirm the click fires.
3. If logs fire but chat doesn't update, the arg shape is wrong — not the delivery mechanism.

**Keep the raw postMessage as fallback** — some future host may process `ui/message` directly. Worth a few lines of dead code.

---

## 20. CSP: image CDN redirect blocked (picsum → fastly) *(Apr 2026)*

**Symptom:** Equipment card images showed broken — console: `Loading the image 'https://fastly.picsum.photos/…' violates Content Security Policy`.

**Why:** `picsum.photos` 302-redirects to `fastly.picsum.photos`. ChatGPT's base `img-src` CSP included `picsum.photos` but **not** `fastly.picsum.photos`. The browser follows the redirect and then blocks the final URL.

**Two-pronged fix:**
1. Add the CDN domain to Python `resourceDomains` (merged into ChatGPT's CSP):
```python
_CSP = {
    "connectDomains": ["https://picsum.photos", "https://fastly.picsum.photos"],
    "resourceDomains": ["https://picsum.photos", "https://fastly.picsum.photos"],
}
```
2. SVG data-URI fallback via `onError` — always renders even if CSP or network fails:
```tsx
<img src={item.image_url} onError={e => {
  (e.target as HTMLImageElement).src = makePlaceholder(item.category, item.sku)
}} />
```
`makePlaceholder` generates a dark-gradient SVG with a category emoji, hue seeded from SKU hash — unique and consistent per item, zero external requests.

**Takeaway:** Any image host that uses a CDN redirect needs **both** domains in `resourceDomains`. Always add an `onError` fallback — you don't control what ChatGPT's CSP allows in future versions.

---

## 21. Tool docstrings are prompt engineering, not just documentation *(Apr 2026)*

**Problem:** The model's text responses repeated what the widget already showed — listing all equipment items, restating prices, narrating specs visible in the iframe.

**Root cause:** A minimal docstring like `"Return full details for one catalog item."` gives the model no guidance on what to say *after* calling the tool. It defaults to summarising the data it got back.

**Fix:** Structure every tool docstring with explicit model-behaviour sections:

```python
def get_equipment_details(sku: str) -> EquipmentDetailsResult:
    """
    Shows full specs, pricing, and features for a single piece of equipment in the widget.

    WHEN TO CALL: User taps a card, asks about a specific SKU, or requests full details.

    WIDGET ALREADY SHOWS: Hero image, SKU, daily/weekly/4-week rates, description,
    spec table, key features — do not repeat any of this verbatim in your text.

    YOUR TEXT RESPONSE (3-4 sentences max):
    - Lead with the best use case for this machine.
    - Mention one standout spec or feature.
    - Give a brief pricing comment.
    - Close with an action offer.
    - Tone: trusted equipment advisor, not a spec sheet narrator.
    """
```

**Sections that matter:**
- `WHEN TO CALL` — prevents the wrong tool firing
- `WIDGET ALREADY SHOWS` — the key line; prevents the model from duplicating widget content
- `YOUR TEXT RESPONSE` — controls length, tone, and what to add beyond the widget

**Caveat (from §6):** Docstrings influence but do not guarantee model behaviour. For critical orchestration, also add a sentence to the GPT App's system instructions.

---

## 22. Widget async actions: idle/sending/sent state machine *(Apr 2026)*

When a widget button triggers an async host call (`sendFollowUpMessage`, `callTool`), the result appears elsewhere — in the chat below, or as an iframe update. The user has no visibility that anything happened.

**Pattern:** Three-state button with `await`:

```tsx
type State = 'idle' | 'sending' | 'sent'

const handleClick = async () => {
  if (state !== 'idle') return          // idempotent — no double-fire
  setState('sending')
  try {
    await sendMessage(message)          // await the host call
    setState('sent')
    setTimeout(() => setState('idle'), 5000)
  } catch {
    setState('idle')
  }
}
```

Labels per state:
- `idle`: action label ("💬 Ask GPT about this equipment")
- `sending`: "⏳ Sending…" — dimmed, disabled
- `sent`: "✓ Sent — check the chat below ↓" — green, disabled, auto-resets after 5s

**Why `await` matters:** The `sendFollowUpMessage` promise resolves when ChatGPT has accepted the message. The green confirmation state is real, not a fake optimistic timer.

**Takeaway:** Any async widget action that produces visible output elsewhere needs this pattern. Without it users double-tap or assume nothing happened.

---

## 13. Raw notes backlog (fill in as you debug)

Copy these prompts into your Google Doc / scratch pad during incidents:

- Exact command, cwd (`pwd`), Python (`which python`).
- Full traceback or MCP client log line.
- What you thought the architecture was vs what the code actually did.
- One sentence: **root cause** vs **symptom**.
- **Fix** and **prevention** (doc, script, or test).

Later, tag notes for **documentation** vs **training** vs **tooling** so PM or DevRel can prioritize.

---

## 14. Suggested team habit

1. Keep **personal running notes** (Google Doc *and/or* this file) **during** debugging—not only the final PR description.
2. After a gnarly fix, spend **two minutes** appending a bullet here (or a dated subsection).
3. Quarterly: skim this file and promote recurring themes into onboarding or checklists in `README.md`.

This repo’s goldmine is **chat + terminal truth**, not only the final tree; the tree changes, but the failure patterns repeat across projects.
