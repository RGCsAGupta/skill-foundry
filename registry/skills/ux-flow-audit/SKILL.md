---
name: ux-flow-audit
description: >-
  Audits end-to-end user journeys and UI flows for state completeness,
  dead-ends, friction, error recovery, permissions, and interrupted-state
  resilience. Use when reviewing wireframes, feature specs, or multi-step flows
  like onboarding, checkout, billing, or settings. Do not use for visual
  heuristic scoring (ux-critique) or writing frontend code (sdlc-implement).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [design, ux, user-flows, edge-states, empty-states, error-recovery]
---

# UX Flow & State Completeness Audit SOP

Ensure every user journey handles real-world edge states, failures, interruptions, and role boundaries cleanly—never just the happy path.

## Preconditions

- A user journey, wireframe description, screen flow, or feature spec is provided.
- Primary user goal and entry point are identifiable (or missing entry points are flagged).

## Workflow

1. **Map entry, intent, and exit criteria**
   - Trace how the user arrives, whether intent/expectations are clear within seconds, and what successful completion looks like.
   - Verify no flow ends on a dead-end confirmation with no logical next step.

2. **Walk the 9-state completeness matrix at every step**
   - Check each screen/step against: (1) first-run/zero-data empty, (2) filtered/search zero-results, (3) loading/long-running latency, (4) partial/truncated data, (5) offline/API timeout, (6) inline validation & error recovery, (7) permission/role/entitlement limits, (8) interruption/refresh/draft preservation, and (9) destructive/irreversible confirmation or undo.

3. **Check friction, cognitive load, and escape hatches**
   - Flag unnecessary form fields, forced context switching (remembering IDs/values across screens), or missing Cancel / Back / Undo paths.

4. **Audit multi-viewport and input constraints**
   - Check how dense steps, tables, modals, or touch targets degrade on narrow viewports, keyboard-only navigation, or slow connections.

5. **Deliver prioritized flow gaps with concrete remedies**
   - Group findings into **Blocking Flow Gaps** (dead ends, data loss, silent failures) vs. **Friction Improvements**, specifying exact state behavior needed.

## Load On Demand

Read [State Completeness Matrix](./references/state-completeness-matrix.md) when auditing complex multi-step journeys (billing, onboarding, permissions, async jobs) to ensure zero missed states.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] End-to-end path from entry to completion and post-completion next step is traced.
- [ ] All 9 non-happy states (empty, zero-search, loading, partial, offline/timeout, validation/recovery, permissions, draft preservation, destructive safety) are explicitly checked.
- [ ] Data-loss traps (wiped form input on error, mid-flow refresh loss) are flagged.
- [ ] Each gap specifies the trigger condition, user impact, and required recovery behavior.

## Failure Modes to Avoid

- Reviewing only happy-path screens with ideal sample data.
- Marking "loading spinner" and "generic error toast" as sufficient without checking inline recovery or input preservation.
- Ignoring role/permission boundaries (read-only users, expired trials, unverified accounts).
- Letting destructive actions execute silently or trapping users in modal/wizard dead ends.
