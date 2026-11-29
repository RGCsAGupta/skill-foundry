# Information Architecture & Product Redesigns

*Sources: Krug (Don't Make Me Think — Trunk Test); Rosenfeld, Morville & Arango (IA 4th ed.); Spencer (Card Sorting & Tree Testing); Cooper (Excise).*

## 1. Information Architecture Rules
1. **Organize by User Task & Mental Model, Not Backend Schema:** Group navigation and controls by what the user is trying to finish (`Queue`, `Drafts`, `History`), not internal database tables or org charts.
2. **Pass the Trunk Test on Every View:** Without scrolling, a user arriving mid-session must immediately see: (a) what app/workspace this is, (b) which view/step they are on, (c) primary navigation sections, (d) local search/filter controls, and (e) a clear way back/out.
3. **Avoid Artificial "3-Click" Compression:** Do not cram every sub-option into top-level nav to reduce click count. Clear information scent and unambiguous labels beat shallow, overloaded menus.

## 2. Redesign Discipline (Fixing Legacy Products Without Breaking Users)
When given an existing interface to redesign:
1. **Audit Before Erasing:** List what the legacy UI already supports (domain fields, workflows, data records, business rules) vs. its actual UX/a11y defects (clickable `<div>`s, placeholder-only labels, low contrast, nag confirmations, horizontal overflow, lost state on errors, auto-send hazards).
2. **Preserve Working Domain Truth:** Keep real terminology, fields, and core capabilities intact—never strip away necessary domain controls just to make a screenshot look minimal.
3. **Fix Structural Defects End-to-End:**
   - Replace `div[onclick]` with native `<button>`/`<a>` + keyboard support.
   - Replace placeholder-only fields with persistent `<label for>` + inline `onBlur` recovery that preserves input.
   - Replace blocking `confirm()` dialogs on routine toggles with instant Undo.
   - Refactor fixed-pixel tables/layouts so `320px` reflow passes cleanly without horizontal page scroll.
