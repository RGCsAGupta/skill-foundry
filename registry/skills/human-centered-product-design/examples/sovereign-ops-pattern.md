# Example: Sovereign Professional Ops Console Decision Contract

Use this pattern when designing dense monitoring, incident triage, or analytical workbenches:

1. **Goal & Posture:** On-call engineers triaging 20+ active alerts continuously during a shift (**Sovereign** posture: high scan density, muted neutral surface, fast keyboard navigation, minimal modal interruption).
2. **Primary Layout:**
   - Top bar: App title, live filter count (`Showing 12 of 25`), search input (`/` shortcut), severity/status chips, `Compact | Comfortable` density toggle, `Clear filters`.
   - Main pane: Dense sortable table showing `ID`, `Severity` (icon + text badge, never color alone), `Title` (`overflow-wrap` safe), `Service`, `Owner`, `Age`.
   - Row selection: Multi-select checkboxes trigger an inline sticky batch bar (`Acknowledge`, `Assign`, `Resolve`) with instant execution + `role="status"` **Undo** toast (no nag modal).
   - Contextual inspection: Clicking a row opens a right-hand **side drawer** (`Escape` to close, focus restored to row) preserving table scroll, filters, and sort state.
3. **Zero-Match State:** Filtering to 0 matches renders an inline empty table state preserving active filter chips and offering a single `Clear filters` button.
