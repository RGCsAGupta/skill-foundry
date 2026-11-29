---
name: ux-critique
description: >-
  Conducts structured UX and accessibility critiques using Nielsen Norman
  Group's 10 usability heuristics, 0-4 severity ratings, visual hierarchy, and
  WCAG 2.2 AA ergonomics. Use when reviewing UI designs, screenshots, live
  pages, or component specs for usability and accessibility issues. Do not use
  for code-level implementation review (sdlc-review) or copy-only audits
  (ux-copy-audit).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [design, ux-critique, heuristics, nng, wcag22, accessibility, usability]
---

# UX Heuristic & Accessibility Critique SOP

Evaluate interfaces systematically against established usability heuristics and accessibility standards, separating objective defects from subjective taste.

## Preconditions

- A screen, prototype, UI code, screenshot, or interface description to evaluate.
- Target user, primary task, and device context (or stated assumptions if omitted).

## Workflow

1. **Anchor context, posture, and primary task**
   - Identify who the user is, their primary task on this surface, and whether the tool is a dense daily workbench (optimize scanability/throughput) or a quick/occasional task (optimize immediate clarity).

2. **Audit against NN/g 10 Usability Heuristics**
   - Inspect: system status visibility, real-world language match, user control/undo, consistency/standards, error prevention, recognition over recall, power-user flexibility, minimalist signal-to-noise, constructive error recovery, and contextual help.

3. **Run the WCAG 2.2 AA & interaction floor check**
   - Check keyboard operability & visible focus, color contrast (`>=4.5:1` text, `>=3:1` UI/large text) + non-color status redundancy, touch/click target size, narrow-viewport reflow, and form label/error structure.

4. **Rate defects on Nielsen's 0–4 Severity Scale**
   - Separate **Objective Defects** (task failure, confusion, accessibility barrier) rated `1` (Cosmetic) to `4` (Catastrophe) from **Subjective Taste Suggestions** (optional visual polish).

5. **Provide concrete, testable fix directions**
   - For every severity `>= 2` issue, state location, violated principle, user impact, and specific fix.

## Load On Demand

Read [Heuristics & WCAG 2.2 Rubric](./references/heuristics-and-wcag-rubric.md) when scoring severity, checking WCAG 2.2 numeric thresholds, or reviewing dense data vs. form surfaces.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Target user, primary task, and context posture are explicitly stated.
- [ ] All relevant NN/g heuristics and WCAG 2.2 AA fundamentals are checked.
- [ ] Objective usability/accessibility defects (with 0–4 severity) are separated from subjective taste notes.
- [ ] Top findings specify exact element/location, user failure mode, and actionable fix.

## Failure Modes to Avoid

- Giving vague praise or taste opinions ("looks cluttered", "make it pop") instead of diagnosing task friction.
- Recommending consumer-marketing whitespace on dense power-user/ops dashboards.
- Missing keyboard navigation, focus visibility, color-only status badges, or tiny targets.
- Listing 20 trivial cosmetic nits ahead of a severity-4 task blocker or accessibility barrier.
