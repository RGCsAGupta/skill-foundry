---
name: ag-ui-a2ui-dynamic-ui
description: >-
  Design, build, and verify controlled dynamic agent UIs combining the AG-UI streaming protocol (@ag-ui/core, @ag-ui/client, @ag-ui/encoder) with Google A2UI v1.0 declarative generative UI surfaces (@a2ui/react, @a2ui/web_core). Covers SSE event contracts, RFC 6902 shared state sync, A2UI v1.0 lifecycle envelopes, @path bindings, Zod-validated component catalogs, requiresUserActivation action gating, origin-verified postMessage preview bridges, vanilla-to-React migration contracts, and cache/Service Worker safety. Use when building interactive agent UIs, tap-to-edit visual previews, or streaming widget surfaces. Do not use for static marketing pages, raw LLM HTML/JS codegen, or non-agent CRUD forms.
license: MIT
metadata:
  version: "1.0.0"
  tags: [ag-ui, a2ui, generative-ui, sse, react, zod, postmessage, wcag, dynamic-ui]
---

# AG-UI + A2UI Controlled Dynamic UI

Build schema-locked, streaming agent user interfaces where **AG-UI** carries real-time transport/state over HTTP+SSE and **A2UI v1.0** declares native, catalog-validated UI surfaces without executable LLM code injection. See [references/sources.md](references/sources.md) for primary specs, verified npm packages, and wire schemas.

## 1. AG-UI Transport & Bidirectional State Contract

1. **Client Request (`RunAgentInput` via `@ag-ui/core` & `@ag-ui/client`):**
   - Submit HTTP `POST` with `{ threadId, runId, messages, state, tools, context, forwardedProps, resume? }` using `HttpAgent` (`@ag-ui/client`) or standard `fetch`.
   - Pass active UI selections (e.g., Tap-to-Edit node metadata) inside `context: [{ description, value }]` and client UI action replies inside `forwardedProps` (e.g., `forwardedProps.a2uiAction`).
2. **Server Stream (`text/event-stream` via `@ag-ui/encoder`):**
   - Emit typed JSON events formatted as SSE `data: <json>\n\n` frames using `EventEncoder`:
     - **Lifecycle:** `RUN_STARTED` -> optional `STEP_STARTED` / `STEP_FINISHED` -> terminal `RUN_FINISHED` or `RUN_ERROR`.
     - **Text:** `TEXT_MESSAGE_START` -> zero or more `TEXT_MESSAGE_CONTENT` -> `TEXT_MESSAGE_END`.
     - **Tools:** `TOOL_CALL_START` -> `TOOL_CALL_ARGS` -> `TOOL_CALL_END` -> `TOOL_CALL_RESULT`.
     - **Shared State:** `STATE_SNAPSHOT` (full state on initial sync/recovery) and `STATE_DELTA` (RFC 6902 JSON Patch ops: `add`, `remove`, `replace`, `move`, `copy`, `test`).
     - **Surface Payloads:** Carry A2UI operations inside `ACTIVITY_SNAPSHOT` (`activityType: "a2ui-surface"`, stable `messageId`) / `ACTIVITY_DELTA` or typed `CUSTOM` events (`name: "a2ui"`).
3. **Bidirectional Handoff Rules:**
   - Treat backend `STATE_SNAPSHOT` / `STATE_DELTA` as authoritative for run outputs; let local UI edits mutate client state optimistically and resync on the next `RunAgentInput`.
   - Always terminate runs with `RUN_FINISHED` or `RUN_ERROR`; handle `AbortController` cancellation cleanly.

## 2. A2UI v1.0 Declarative Surface & Action Gating

1. **Core `agent_to_renderer` Envelopes (`"version": "1.0"`):**
   - `createSurface`: `{ surfaceId, catalogId, components?, dataModel? }` (supports single-message instantiation with inline components and initial data).
   - `updateComponents`: `{ surfaceId, components: [...] }` using a **flat adjacency list** (`id`, `component`, `children: string[]`) so streamed UI updates never break deeply nested trees.
   - `updateDataModel`: `{ surfaceId, path, value }` applying JSON Pointer upserts to the surface's isolated data model.
   - `deleteSurface`: `{ surfaceId }` tearing down the surface and clearing local bindings.
2. **Reactive Bindings & Metadata:**
   - Bind component properties to surface data via `{"@path": "/json/pointer"}` so data updates re-render leaf widgets without rebuilding layout structure.
   - Use `@`-prefixed v1.0 keys for dynamic invocations (`@call`) and envelope metadata (`@catalogId`, `@accessibility`, `@metadata`).
3. **Schema-Locked Component Catalog + Zod Guardrails:**
   - Reject open-ended HTML/JS/CSS generation. Bind every surface to a versioned `catalogId` mapping allowed component names to a strict Zod discriminated union (`.strict()`).
   - Validate **every** incoming A2UI message and component prop object before rendering; drop or render an explicit error fallback for unknown component types, invalid paths, or excess props.
4. **Human-in-the-Loop Action Gating (`renderer_to_agent`):**
   - **Conversational Actions (`action`, v0.9 legacy `userAction`):** `{ version: "1.0", action: { name, surfaceId, context } }` sends resolved user intent to start a new agent turn.
   - **Deterministic RPC (`callAgentFunction` / `agentFunctionResponse`):** Invokes backend catalog functions (`surfaceId`, `functionCallId`, `callFunction`) without triggering an LLM turn; correlate replies on `functionCallId` with mutually exclusive `value` or `error` (`{ code, message }`).
   - **User Activation Policy (`requiresUserActivation: true`):** Declare `requiresUserActivation: true` on state-mutating or destructive catalog functions (`catalog_definition.json`). The renderer MUST allow execution only from an explicit user gesture (click/tap/key activation) and reject passive bindings, validation checks, or unsolicited agent triggers.

## 3. Production Patterns: Bridge, Migration & Cache Safety

1. **Controlled Catalog vs. Raw HTML:**
   - Never inject LLM strings into `innerHTML`, `dangerouslySetInnerHTML`, `srcdoc` with scripts, or `eval`. Render strictly through catalog-registered components with automatic text escaping and strict CSP.
2. **Origin-Verified `postMessage` Preview Bridge (Tap-to-Edit):**
   - Always pass an explicit `targetOrigin` (never `"*"`) on `postMessage`.
   - On every `message` listener, verify **both** `event.origin === ALLOWED_ORIGIN` and `event.source === expectedWindow` before Zod-validating the envelope.
   - Keep bridge payloads minimal and typed: preview -> host (`{ type: "preview:select", targetId, jsonPointer, label }`) populates AG-UI `RunAgentInput.context`; host -> preview (`{ type: "host:highlight" | "host:reload", ... }`) syncs visual focus.
   - Sandbox untrusted preview iframes; never combine `allow-scripts` and `allow-same-origin` on untrusted content.
3. **Zero-Framework -> React/Vite Migration Contract:**
   - Freeze one backend wire contract (HTTP POST `RunAgentInput` -> AG-UI SSE with embedded A2UI v1.0 envelopes, or optional NDJSON/JSONL framing over the same schema).
   - **Stage 1 (Zero-Framework):** Parse SSE via `fetch` + `ReadableStream` line splitter -> run shared Zod validators -> dispatch to `Map<ComponentType, (props, dataModel) => HTMLElement>`.
   - **Stage 2 (React/Vite):** Swap only the client shell to `@ag-ui/client` (`HttpAgent`) + `@ag-ui/core` types + `@a2ui/react` / React catalog map (`Record<ComponentType, React.FC>`). Zero backend protocol changes required.
4. **Cache & Service Worker Safety:**
   - Serve all SSE (`text/event-stream`) and dynamic `/api/*` routes with `Cache-Control: no-store, no-transform` (and `X-Accel-Buffering: no` behind reverse proxies) so CDNs/browsers never buffer streams or serve stale state.
   - Scope preview Service Workers strictly to preview paths or a dedicated preview origin. Inside any SW `fetch` handler, immediately bypass (`return` without `event.respondWith`) for `/api/*`, `Accept: text/event-stream`, non-GET requests, and `Cache-Control: no-store` responses.

## 4. Verification Gate

Run all four checks before declaring a dynamic UI change complete:
- [ ] **Schema & Catalog Gate:** Automated tests verify valid/invalid AG-UI events, A2UI v1.0 envelopes (`createSurface`, `updateComponents`, `updateDataModel`, `deleteSurface`, `action`, `callAgentFunction`), unknown component rejection, and `requiresUserActivation` blocking non-gesture invocations.
- [ ] **SSE Contract Gate:** Integration test confirms `Content-Type: text/event-stream`, `Cache-Control: no-store`, ordered `RUN_STARTED` -> payload events -> `RUN_FINISHED`/`RUN_ERROR`, RFC 6902 `STATE_DELTA` application, and clean abort/reconnect recovery.
- [ ] **WCAG 2.2 AA Accessibility Gate:** Verify every interactive catalog widget meets SC 2.5.8 target size (`>= 24x24` CSS px minimum; `>= 44x44` px recommended on touch surfaces), SC 1.4.3 text contrast (`>= 4.5:1` normal, `>= 3:1` large), SC 1.4.11 non-text UI/focus contrast (`>= 3:1`), and full keyboard navigation.
- [ ] **Live Browser Network & DOM Gate:** Confirm zero console/runtime errors, zero raw-HTML injection sinks, `postMessage` drops spoofed-origin messages, preview Service Worker never intercepts `/api/*` or SSE streams, and end-to-end Tap-to-Edit -> AG-UI `context` -> A2UI render -> gated user action succeeds.

## 5. Failure Modes to Avoid

- **Rendering Raw LLM HTML/Scripts:** Bypassing the component catalog invites XSS, layout breakage, and prompt-injected UI phishing.
- **Wildcard `postMessage("*")` or Missing `event.origin` Check:** Allows cross-origin frames to forge Tap-to-Edit selections or hijack host state.
- **Unscoped Preview Service Worker:** A preview PWA registered at `/` intercepts host `/api/*` or SSE streams, breaking live agent updates with stale cached responses.
- **Missing `Cache-Control: no-store` / Proxy Buffering on SSE:** Causes reverse proxies or CDNs to batch events until timeout, making streaming UIs appear frozen.
- **Auto-Executing Destructive Catalog Functions:** Omitting `requiresUserActivation: true` lets model-emitted bindings trigger billing, publish, or delete actions without explicit user click/tap.
- **Nonexistent Package Imports:** Use verified npm packages (`@ag-ui/core`, `@ag-ui/client`, `@ag-ui/encoder`, `@a2ui/react`, `@a2ui/web_core`, `@a2ui/lit`); do not assume `@a2ui/core` or `@ag-ui/a2ui` exist on npm.
