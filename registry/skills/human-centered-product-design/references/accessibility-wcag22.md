# Accessibility & Inclusive Ergonomics (WCAG 2.2 AA & WAI-ARIA APG)

*Sources: W3C WCAG 2.2 Recommendation (2023); WAI-ARIA Authoring Practices Guide (APG); Microsoft Inclusive Design Toolkit; Apple HIG; Material Design 3.*

## 1. Semantic HTML & ARIA Contract
- **First Rule of ARIA:** Use native `<button>`, `<a href>`, `<input>`, `<select>`, `<dialog>`, `<table>` (`<th scope>`), and `<main>`/`<nav>`/`<header>` landmarks before reaching for `role="..."`.
- **Never attach `onclick` to a `<div>` or `<span>`:** Non-native clickable elements break keyboard focus, `Enter`/`Space` activation, and screen-reader announcements.
- **Accessible Names:** Every icon-only button requires `aria-label` (or visually hidden text) and `aria-hidden="true"` on the decorative SVG.

## 2. WCAG 2.2 Level AA New & Core Requirements
- **1.4.3 Contrast Minimum:** `≥4.5:1` for normal text, `≥3:1` for large text (`≥18pt` or `≥14pt` bold) and UI component borders/focus indicators. Never rely on color alone for status.
- **1.4.10 Reflow (320 CSS px / 400% Zoom):** Zero 2D horizontal document scrolling at `320px` viewport width. Set `min-width: 0` on flex/grid children and `overflow-wrap: anywhere` on long IDs/URLs.
- **2.4.11 Focus Not Obscured (Minimum):** Sticky headers, footers, or banners must never completely hide the keyboard-focused element. Add `scroll-margin-top` matching sticky header height and reserve bottom padding above sticky action bars.
- **2.5.7 Dragging Movements:** Any drag-and-drop, slider, or reorder interaction must offer an equivalent single-pointer button/click control (e.g., `Move up`/`Move down` or `Browse files` button).
- **2.5.8 Target Size (Minimum):** `≥24×24 CSS px` minimum floor for every interactive element (use `≥44×44 CSS px` on mobile, forms, and primary buttons).
- **3.2.6 Consistent Help:** Keep help/support links or toggles in a consistent relative location across views.
- **3.3.7 & 3.3.8:** Avoid redundant entry in multi-step flows and never block paste or require cognitive puzzles to authenticate.

## 3. Keyboard & Live Region Patterns (WAI-ARIA APG)
- **Dialogs/Drawers:** Move focus inside on open, trap `Tab` inside modal dialogs, close on `Escape`, and restore focus to the triggering element on close.
- **Tabs & Menus:** `ArrowLeft`/`ArrowRight` (or `Up`/`Down`) between items; `aria-selected` / `aria-expanded` kept synchronized.
- **Dynamic Updates:** Announce status/undo toasts with `role="status"` (`aria-live="polite"`) and urgent blocking errors with `role="alert"`.
- **Motion Sensitivity:** Wrap transitions/animations in `@media (prefers-reduced-motion: reduce)` or disable non-essential motion when requested.
