# Product Posture & Context-Appropriate Density

*Sources: Cooper et al. (About Face, Sovereign/Transient/Daemonic postures & Excise); IBM Carbon Design System (Data Table Density); Nielsen Norman Group (Progressive Disclosure vs. Expert Density).*

## 1. Posture Calibration

| Dimension | Sovereign (Ops, IDEs, Analytics, Trading) | Transient (Mobile Utilities, Checkout, Onboarding) | Public / Walk-Up (Portals, Kiosks) |
|---|---|---|---|
| **Attention & Duration** | Sustained hours; primary workspace | Seconds to minutes; task-and-exit | Brief, infrequent; zero training |
| **Visual Style** | Muted surfaces, subtle borders, high signal-to-noise | Clear primary focal point, focused CTA | High contrast, unambiguous visual hierarchy |
| **Density** | Compact/configurable (`28–40px` table rows, multi-column triage) | Spacious single-column cards/steps | Generous spacing, linear progression |
| **Command Modalities** | Visible toolbar + keyboard shortcuts (`/` search, `j`/`k` navigate, `Esc` close) | Large touch targets (`≥44px`), minimal choices | Explicit labeled buttons, no hidden gestures |

## 2. Dense Enterprise Tables & Workbenches
1. **Primary Triage Layer:** Keep the 3–5 columns needed for triage/comparison directly visible (e.g., ID/Name, Status badge with icon+text, Severity, Owner, Updated time). Do not hide primary status behind a click.
2. **User-Selectable Density Toggle:** Provide `Compact` vs. `Comfortable` density controls in the table toolbar, keeping header (`<thead>`) row height and batch action bar height synchronized with body rows.
3. **Preserve List Context via Side Drawers / Inline Expanders:** Inspecting an item must open a contextual drawer or expandable row rather than navigating away and losing scroll position, filters, and sort order.
4. **Filter & Bulk Action Discipline:**
   - Show active filter chips + match count (`Showing 6 of 25`) + one-click `Clear filters`.
   - Zero-match state must keep filters visible and editable with `Clear all filters`.
   - Bulk actions on selected rows appear in a non-shifting contextual bar and execute reversible changes with an immediate **Undo** toast rather than nag modals.
5. **Responsive Reflow on Narrow Viewports:** Wrap wide tables inside a locally scrollable container (`overflow-x: auto`) or adapt to compact stacked triage cards below `640px` so the *document body* never scrolls horizontally at `320px`.
