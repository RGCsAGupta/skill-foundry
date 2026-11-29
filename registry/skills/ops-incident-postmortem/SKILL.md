---
name: ops-incident-postmortem
description: >-
  Produces blameless SRE incident postmortems with verified UTC timelines,
  quantified customer impact, systemic technical and process root causes,
  detection/recovery gaps, and verifiable preventive action items. Use after an
  outage, data incident, or operational failure. Do not use for live bug
  debugging (sdlc-debug) or pre-launch planning (ops-premortem-plan).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [ops, postmortem, sre, incident-response, blameless-rca, reliability]
---

# Blameless Incident Postmortem SOP

Analyze operational incidents systematically to eliminate systemic failure paths—never to blame individuals.

## Preconditions

- An incident, outage, security/data error, or severe operational failure has occurred and been stabilized (or raw logs/notes exist).
- Incident timeline, alerts, or notes are provided (flag missing timestamps/metrics as gaps rather than inventing them).

## Workflow

1. **Quantify impact and confirm blameless scope**
   - Summarize severity, affected users/systems, duration (start, detection, mitigation, full resolution in UTC), and business/customer impact.
   - Frame every human action under the assumption that responders acted rationally with the tools and info available at the time.

2. **Reconstruct an exact, evidence-backed timeline**
   - Record chronological UTC timestamps across: trigger/deploy, symptom onset, alert/report, escalation, mitigation attempts, and recovery.
   - Mark missing timestamps explicitly as `[Timeline gap to verify]`.

3. **Analyze systemic root and contributing causes (Why, not Who)**
   - Trace both the technical trigger and why existing safeguards failed across **Prevention**, **Detection**, and **Mitigation/Recovery**.
   - Use iterative "Why?" questioning down to systemic gaps (missing automated check, misleading runbook, unthrottled retry, missing alert), never stopping at "human error."

4. **Capture What Went Well alongside Gaps**
   - Document lucky breaks and effective responses to reinforce good tooling/behaviors.

5. **Assign concrete, verifiable corrective actions**
   - Categorize actions as **Prevent**, **Detect**, or **Mitigate**; require a specific deliverable, priority (`P0/P1/P2`), owner, due date, and verification proof—banning vague actions like "be more careful."

## Load On Demand

Read [Blameless Postmortem Guide](./references/blameless-postmortem-guide.md) when reconstructing complex timelines, categorizing systemic causes, or auditing action-item quality.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Customer impact and Time-to-Detect / Time-to-Mitigate are quantified (or gaps flagged).
- [ ] Timeline uses verified UTC facts with zero fabricated timestamps.
- [ ] Root-cause analysis focuses strictly on system/process gaps with zero individual blame.
- [ ] Corrective actions cover Prevent/Detect/Mitigate and each has concrete deliverable, owner, priority, and verification check.

## Failure Modes to Avoid

- Concluding "engineer forgot to check X" instead of fixing why the system allowed an unverified deploy or silent failure.
- Fabricating precise timestamps, error rates, or customer counts absent from incident records.
- Writing non-actionable follow-ups ("pay closer attention", "improve monitoring" without specifying which alert/threshold).
- Focusing only on the initial trigger while ignoring slow detection (`TTD`) or painful recovery (`TTM`).
