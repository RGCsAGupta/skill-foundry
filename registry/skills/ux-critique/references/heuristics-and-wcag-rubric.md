# Heuristics & WCAG 2.2 Rubric

Reference guide combining Nielsen Norman Group's 10 Usability Heuristics, Severity Scale, and WCAG 2.2 AA numeric baselines.

## 1. Nielsen's 0–4 Severity Scale

| Rating | Label | Meaning | Release Action |
| :--- | :--- | :--- | :--- |
| **4** | **Usability Catastrophe** | Blocks task completion, causes data loss, or creates severe accessibility barrier | Imperative to fix before release |
| **3** | **Major Problem** | High friction, repeated errors, or significant confusion for many users | High priority fix |
| **2** | **Minor Problem** | Slows users slightly or annoys without blocking completion | Fix when capacity allows |
| **1** | **Cosmetic** | Visual inconsistency with negligible task impact | Optional polish |

## 2. NN/g 10 Heuristics Quick Audit

1. **Visibility of System Status:** Timely feedback (`<1s`), clear active/selected/saving/disabled states.
2. **Match Between System & Real World:** Familiar domain terms; natural logical order; zero internal DB/API jargon.
3. **User Control & Freedom:** Easy Back/Cancel/Undo; safe exit from modals/wizards without losing context.
4. **Consistency & Standards:** Identical controls behave identically; matches platform/keyboard conventions.
5. **Error Prevention:** Constrain inputs, isolate destructive controls, confirm irreversible actions, warn before unsaved loss.
6. **Recognition Over Recall:** Visible labels/options, recent items, inline context—never force memorizing values across screens.
7. **Flexibility & Efficiency:** Keyboard navigation, bulk triage, defaults, and shortcuts for repeat users without cluttering novices.
8. **Aesthetic & Minimalist Design:** Strong visual hierarchy; every visible element earns its space for the current task.
9. **Recognize, Diagnose, Recover from Errors:** Plain-language cause + exact corrective step tied to the offending field.
10. **Help & Documentation:** Contextual hints/examples right where hesitation happens (placeholders are never a substitute for labels).

## 3. WCAG 2.2 AA & Ergonomics Baseline

- **Contrast:** `>= 4.5:1` normal text; `>= 3.0:1` large text, UI borders, icons, and focus rings. Never rely on color alone for status (pair with text/icon).
- **Keyboard & Focus (2.4.11):** Full `Tab` / `Enter` / `Escape` / `Arrow` operability; visible focus ring not hidden behind sticky headers/footers.
- **Targets (2.5.8 / Mobile):** `>= 44x44 px` on mobile/touch & primary form controls; `>= 24x24 px` floor (or 24px spacing) on dense desktop controls.
- **Reflow (1.4.10):** Zero horizontal page overflow at `320px` CSS width (wrap wide tables in local horizontal scroll containers).
- **Forms:** Permanent visible `<label>` above/beside inputs, grouped checkboxes/radios, clear inline error association, never block paste.
- **Reduced Motion:** Respect `@media (prefers-reduced-motion: reduce)` for any non-essential transition or animation.

## 4. Objective Defect vs. Subjective Taste Separation

| Objective Usability / A11y Defect | Subjective Taste Preference |
| :--- | :--- |
| Low contrast text (`2.8:1`), missing focus ring, unlabeled icon button | Preferring slate blue over warm gray accent |
| Primary action hidden below fold or indistinguishable from secondary action | Preferring rounded vs. sharp card corners |
| Table truncates key triage IDs behind hover tooltip | Preferring airy cards vs. compact rows on a non-dense marketing page |

## 5. Critique Output Format

1. **Context & Posture:** User, task, device, Sovereign vs. Transient posture.
2. **Top Defects (Severity 4 -> 2):** `[Severity] Location — Heuristic/WCAG — User Failure — Concrete Fix`.
3. **Optional Visual Polish (Severity 1 / Taste):** Clearly labeled non-blocking notes.

