# Primary Sources & Protocol Contracts

Retrieved and verified on `2026-11-29`.

## Official Specifications, Repositories & Verified Packages

### 1. AG-UI Protocol (Agent-User Interaction)
- **AG-UI Official Documentation & Protocol Spec**  
  https://docs.ag-ui.com/  
  https://github.com/ag-ui-protocol/ag-ui  
  *Key contracts:* HTTP POST `RunAgentInput` (`threadId`, `runId`, `parentRunId?`, `state`, `messages`, `tools`, `context`, `forwardedProps`, `resume?`) -> Server-Sent Events (`text/event-stream`) stream of typed JSON `EventType` frames.
- **Verified npm Packages (`2026-11-29`):**
  - `@ag-ui/core@1.0.5` — TypeScript event/input definitions and runtime Zod schemas.
  - `@ag-ui/client@1.0.5` — Client SDK including `HttpAgent` for connecting frontends to AG-UI servers.
  - `@ag-ui/encoder@1.0.5` — `EventEncoder` for serializing typed AG-UI events to SSE (`data: {...}\n\n`).
  - `@ag-ui/proto@1.0.5` — Optional Protocol Buffers event codec.
  - *Note:* `@ag-ui/a2ui` is **not** published on npm as of `2026-11-29`; embed A2UI operations inside standard AG-UI `ACTIVITY_SNAPSHOT` (`activityType: "a2ui-surface"`) or `CUSTOM` events.
- **IETF RFC 6902 — JavaScript Object Notation (JSON) Patch**  
  https://datatracker.ietf.org/doc/html/rfc6902  
  *Key contract:* `STATE_DELTA` emits RFC 6902 patch arrays (`add`, `remove`, `replace`, `move`, `copy`, `test`) over JSON Pointer (RFC 6901) paths.

### 2. Google A2UI v1.0 (Agent-to-User Interface)
- **A2UI Official Specification & Repository**  
  https://a2ui.org/  
  https://github.com/a2ui-project/a2ui (and https://github.com/google/A2UI)  
  *Key v1.0 contracts:*
  - Wire envelopes: `agent_to_renderer` and `renderer_to_agent` with `"version": "1.0"`.
  - Surface lifecycle messages: `createSurface` (supports inline `components` + `dataModel`), `updateComponents` (flat adjacency list by `id`), `updateDataModel` (JSON Pointer path upsert), `deleteSurface`.
  - Dynamic bindings & metadata prefixes: `@path` (JSON Pointer data binding), `@call` (catalog function invocation), `@catalogId`, `@accessibility`, `@metadata`.
  - Bidirectional function RPC & action gating: `action` (legacy v0.9 `userAction`), `callAgentFunction`, `agentFunctionResponse` (correlates on `functionCallId` with mutually exclusive `value` or `error: { code, message }`), and `requiresUserActivation: true` in `catalog_definition.json` to block non-gesture execution.
- **Verified npm Packages (`2026-11-29`):**
  - `@a2ui/react@0.16.1` — React renderer for A2UI surfaces.
  - `@a2ui/web_core@0.16.1` — Core web A2UI message processor & surface state engine.
  - `@a2ui/lit@0.16.0` — Lit web-components A2UI renderer.
  - *Note:* `@a2ui/core` is **not** published on npm; use `@a2ui/web_core`.

### 3. Web Platform Security, Caching & Accessibility Standards
- **MDN — `Window.postMessage()`**  
  https://developer.mozilla.org/en-US/docs/Web/API/Window/postMessage  
  *Key requirements:* Never use `"*"` for sensitive `targetOrigin`; validate `event.origin` and `event.source` before parsing `event.data`.
- **MDN — Server-Sent Events (`text/event-stream`) & `Cache-Control: no-store`**  
  https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events  
  https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Cache-Control  
  *Key requirements:* Send `Cache-Control: no-store, no-transform` on SSE and dynamic API responses so browsers, shared caches, and proxies neither store nor buffer event chunks.
- **MDN — Service Worker API**  
  https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API  
  *Key requirements:* Service Worker Cache API is independent of HTTP cache; scope preview workers narrowly and bypass `/api/*`, `text/event-stream`, and `no-store` responses in `fetch` listeners.
- **W3C — Web Content Accessibility Guidelines (WCAG) 2.2**  
  https://www.w3.org/TR/WCAG22/  
  *Key Level AA criteria:*
  - **SC 2.5.8 Target Size (Minimum):** Interactive pointer targets `>= 24x24` CSS px (or 24px spacing exception; target `>= 44x44` CSS px on mobile/touch UIs).
  - **SC 1.4.3 Contrast (Minimum):** `>= 4.5:1` for normal text, `>= 3:1` for large text (`>= 18pt` regular or `>= 14pt` bold).
  - **SC 1.4.11 Non-text Contrast:** `>= 3:1` for active UI component boundaries, icons, states, and focus indicators.

---

## Reference Wire Contracts

### A. AG-UI Event Stream Carrying A2UI v1.0 Surface
```text
HTTP/1.1 200 OK
Content-Type: text/event-stream; charset=utf-8
Cache-Control: no-store, no-transform
X-Accel-Buffering: no

data: {"type":"RUN_STARTED","threadId":"thr_1","runId":"run_1"}

data: {"type":"STATE_SNAPSHOT","snapshot":{"selectedPointer":"/hero/headline","dirty":false}}

data: {"type":"ACTIVITY_SNAPSHOT","messageId":"msg_ui_1","activityType":"a2ui-surface","content":{"a2ui_operations":[{"version":"1.0","createSurface":{"surfaceId":"edit_card","catalogId":"urn:app:catalog:v1","components":[{"id":"root","component":"Card","children":["title","input","applyBtn"]},{"id":"title","component":"Text","text":"Edit Headline"},{"id":"input","component":"TextField","label":"Headline","value":{"@path":"/draft/headline"}},{"id":"applyBtn","component":"Button","label":"Apply Preview","action":{"name":"apply_patch","context":{"headline":{"@path":"/draft/headline"}}}}],"dataModel":{"draft":{"headline":"Fresh Sourdough Daily"}}}}]}}

data: {"type":"STATE_DELTA","delta":[{"op":"replace","path":"/dirty","value":true}]}

data: {"type":"RUN_FINISHED","threadId":"thr_1","runId":"run_1"}
```

### B. A2UI v1.0 `renderer_to_agent` Messages
```json
// 1. User-initiated conversational action (starts next agent turn)
{
  "version": "1.0",
  "action": {
    "name": "apply_patch",
    "surfaceId": "edit_card",
    "context": { "headline": "Wood-Fired Sourdough Daily" }
  }
}

// 2. Deterministic backend RPC (no LLM turn required)
{
  "version": "1.0",
  "callAgentFunction": {
    "surfaceId": "edit_card",
    "functionCallId": "fc_01",
    "callFunction": {
      "@call": "validatePriceFormat",
      "@catalogId": "urn:app:catalog:v1",
      "args": { "raw": "$14.50" }
    }
  }
}
```

### C. Zero-Framework -> React/Vite Frontend Migration Contract

| Layer | Stage 1 (Zero-Framework DOM) | Stage 2 (React + Vite) | Backend Change |
| --- | --- | --- | --- |
| Request | `fetch(url, { method: "POST", body: JSON.stringify(runAgentInput) })` | `HttpAgent` (`@ag-ui/client`) | None |
| Stream Decode | `ReadableStream` UTF-8 SSE `data:` frame parser | `HttpAgent.runAgent(...)` subscriber | None |
| Validation | Shared Zod schema (`A2UIOperationSchema`, `CatalogComponentSchema`) | Identical shared Zod schema | None |
| Surface Engine | Lightweight `Map<surfaceId, { components, dataModel }>` | `@a2ui/web_core` + `@a2ui/react` | None |
| Catalog Renderer | `Map<ComponentType, (props, resolvePath) => HTMLElement>` | `Record<ComponentType, React.FC<Props>>` | None |
| Preview Bridge | `window.addEventListener("message", strictOriginGuard)` | Custom hook wrapping identical `strictOriginGuard` | None |
