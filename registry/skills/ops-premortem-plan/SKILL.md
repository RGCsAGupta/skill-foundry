---
name: ops-premortem-plan
description: >-
  Runs Gary Klein pre-launch premortems and project execution planning to map
  critical-path dependencies, single-threaded owners, early-warning tripwires,
  and pre-committed mitigations. Use when kicking off projects or stressful
  launches before execution starts. Do not use for analyzing an incident that
  already occurred (ops-incident-postmortem).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [ops, premortem, gary-klein, risk-management, project-planning, tripwires]
---

# Project Premortem & Execution Risk SOP

Assume the initiative has already failed months from now, work backward to surface blind spots safely, and wire tripwires and mitigations into the plan before day one.

## Preconditions

- A project, launch, migration, or cross-functional initiative plan exists (or is being kicked off).
- Core goal, timeline, and involved teams/dependencies are identifiable.

## Workflow

1. **Lock scope, critical path, and single-threaded owners**
   - Identify the target outcome, hard deadlines, sequential critical-path milestones, and a single owner per workstream (never "shared team ownership").

2. **Run Gary Klein's Prospective Hindsight exercise**
   - Frame explicitly: *"It is 6 months after launch/deadline and this initiative failed badly. What happened?"*
   - Generate concrete failure scenarios across technical/execution, dependency/vendor, adoption/value, operational/support, and compliance/security vectors.

3. **Score failure vectors by Likelihood x Impact x Detectability**
   - Highlight silent failures (things that break without immediate alarms) alongside catastrophic blockers.

4. **Attach concrete preventive actions and early-warning tripwires**
   - For every top failure mode, specify: (a) **Preventive Action Now** (before build/launch), (b) **Early-Warning Tripwire** (leading indicator showing it's happening early), and (c) **Contingency / Contingency Owner**.

5. **Output an execution-ready Risk & Dependency Plan**
   - Present critical path, dependency handoffs, and the top-risk mitigation table ready to track in weekly check-ins.

## Load On Demand

Read [Premortem Playbook & Tripwire Matrix](./references/premortem-playbook.md) when facilitating a team premortem, auditing cross-team dependencies, or designing leading tripwire metrics.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Critical path and single-threaded milestone owners are explicit.
- [ ] Failure scenarios span technical, dependency, adoption, and operational dimensions—not just engineering bugs.
- [ ] Every top risk has a preventive mitigation *before* launch plus an observable early-warning tripwire.
- [ ] External/cross-team dependencies specify exact handoff dates and fallback plans.

## Failure Modes to Avoid

- Listing vague boilerplate risks ("scope creep", "communication issues") with no concrete mechanism or mitigation.
- Stopping at "mitigate later" without naming an owner, deadline, or measurable tripwire.
- Ignoring optimism bias on third-party approvals, data migrations, legal reviews, or QA soak time.
- Confusing a pre-launch risk plan with a post-incident postmortem.
