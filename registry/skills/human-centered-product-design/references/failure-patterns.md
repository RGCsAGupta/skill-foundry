# Common UX/UI Failure Patterns (Anti-Patterns to Reject)

Use this checklist to spot and eliminate recurring product design failures before delivery:

1. **Aesthetic-Over-Usability SaaS Card Clutter:** Chopping dense operational data into oversized uniform rounded cards with decorative gradients, forcing operators to scroll excessively instead of scanning aligned table columns.
2. **Clickable `<div>` Syndrome:** `<div class="btn" onclick="...">` with no `tabindex`, keyboard handler, or button role—completely inaccessible to keyboard and screen-reader users.
3. **Placeholder-Only Forms & Input Wiping:** Missing `<label>`, gray-on-white placeholder text that vanishes on focus, errors firing on the first keystroke, or clearing the entire form when a validation rule fails.
4. **Silent Zero-Results Dead End:** Filtering a list to zero matches shows only "No items" while hiding the active filter controls, leaving users stranded without a `Clear filters` action.
5. **Nag-Dialog Excise on Reversible Actions:** Popping up `window.confirm("Are you sure?")` on routine status toggles, dismissals, or archive actions instead of applying immediately with an Undo toast.
6. **Color-Only Status Encoding:** Red/green dots with no text label or icon distinction (`Inconclusive` vs. `Delayed` vs. `On time` indistinguishable for color-vision deficiency).
7. **Obscured Focus Under Sticky Chrome:** A fixed header or bottom bar covers the active button/input when tabbing down the page (`WCAG 2.4.11` violation).
8. **Auto-Sending / Uncalibrated AI Outputs:** Automatically firing AI-generated messages or displaying confident prose with no source grounding, no uncertainty cue, no inline edit, and no manual fallback.
9. **Mobile Thumb-Zone Inversion:** Placing primary navigation or frequent mobile actions exclusively in the top corners while leaving the lower thumb arc empty.
10. **Drag-Only Interactions:** Requiring drag-and-drop to upload files or reorder items without providing a clickable button alternative (`WCAG 2.5.7` violation).
