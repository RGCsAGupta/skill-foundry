---
name: ops-status-brief
description: >-
  Drafts BLUF executive and stakeholder status updates with objective
  Red/Yellow/Green health criteria, outcome progress vs. plan, real blockers,
  and explicit leadership asks. Use for weekly/monthly project updates or exec
  reviews. Do not use for strategic choice proposals (ops-decision-memo) or
  incident postmortems (ops-incident-postmortem).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [ops, status-update, bluf, executive-communication, rag-status, program-management]
---

# Executive Status Brief SOP

Deliver crisp, honest, BLUF status reports focused on milestone health, actual blockers, and specific decisions needed—never activity padding.

## Preconditions

- Project updates, milestone notes, metrics, or raw team status inputs exist.
- Reporting cadence or target stakeholder audience is identifiable.

## Workflow

1. **Assign an honest, criteria-based RAG status (Red / Yellow / Green)**
   - **Green:** On track for committed date/outcome with no unmitigated critical risks.
   - **Yellow:** At risk (date/scope/metric) with an active recovery plan inside the team's control.
   - **Red:** Off track; requires external escalation, scope cut, deadline shift, or executive decision.

2. **Lead with the BLUF summary (<= 3 sentences)**
   - State overall health, the single biggest shift since the last update, and whether leadership action is needed right now.

3. **Report outcomes vs. plan, not a diary of meetings**
   - Compare completed milestones and key metrics against prior commitments; explicitly call out slipped dates rather than silently moving goalposts.

4. **Surface real blockers and specific leadership asks**
   - For every Yellow/Red driver, state root cause, mitigation owner, and exact ask (decision, unblock, headcount, scope trade) with a due date.

5. **Keep length scannable for busy readers**
   - Target a 60-second read; push detailed logs or sub-team notes into an optional appendix.

## Load On Demand

Read [Executive Status Rubric](./references/exec-status-rubric.md) when calibrating Red/Yellow/Green thresholds or formatting multi-workstream executive rollups.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Overall RAG rating matches stated milestone/metric reality (no "watermelon" green-outside/red-inside reporting).
- [ ] Opening BLUF states status, major delta, and whether action is needed.
- [ ] Progress compares actuals vs. prior commitments (outcomes, not busywork lists).
- [ ] Every Yellow/Red blocker lists an owner, recovery plan, and concrete ask/deadline if external help is needed.

## Failure Modes to Avoid

- "Watermelon status" (marking Green while key dates are slipping or dependencies are blocked).
- Listing 15 routine activities ("held syncs, reviewed PRs") while hiding whether the milestone will ship on time.
- Writing vague asks ("need alignment from leadership") instead of a binary decision and date.
- Silently shifting target dates without noting the slip from the prior baseline.
