# Premortem Playbook & Tripwire Matrix

Reference guide distilled from Gary Klein (*Performing a Project Premortem*, HBR) and critical-path program management.

## 1. Why Prospective Hindsight Works

Forward-looking risk checks ("What might go wrong?") trigger optimism bias and social conformity. Framing failure as **already having happened** ("It failed—explain why") makes surfacing uncomfortable truths objective and expected.

## 2. Five Failure Lenses to Cover

1. **Technical / Data Reality:** Scale bottlenecks, dirty legacy data, third-party rate limits, migration rollbacks.
2. **Dependency / Critical Path:** Waiting on another team's API, security review, legal sign-off, or vendor provisioning.
3. **Adoption / Customer Friction:** Users ignore it, onboarding fails, existing workflows break, pricing confuses buyers.
4. **Operational / Support Load:** On-call alerts flood, support lacks tools/refund powers, manual ops don't scale.
5. **Scope / Governance Drift:** Unclear DRI, silent requirement expansion, unreviewed last-minute shortcuts.

## 3. Risk & Tripwire Table Template

| Failure Scenario (Written in Past Tense) | Impact / Likelihood | Preventive Action (Before Launch) | Early-Warning Tripwire | Contingency & Owner |
| :--- | :--- | :--- | :--- | :--- |
| *"Legacy data migration corrupted 8% of active orgs"* | High / Med | Dry-run migration on anonymized prod snapshot + checksum audit | Checksum mismatch >0% in staging dry-run | Pause ramp; run auto-restore script (`Eng DRI`) |
| *"Legal review delayed launch 4 weeks"* | High / High | Submit draft data-flow doc in Week 1, not Week 6 | No initial Legal feedback by Day 10 | Descope regulated region for v1 (`PM DRI`) |

## 4. Dependency Handoff Rule

Every external dependency must log: **Deliverable -> Provider -> Consumer -> Due Date -> Lead Time Buffer -> Fallback if Late**. Never place an unconfirmed external date directly on the critical path with zero buffer.

## 5. Early-Warning Tripwire Standards

A good tripwire fires **weeks before launch**, not on launch day:
- **Bad tripwire:** *"Users complain after release"* (lagging, too late).
- **Good tripwire:** *"Dogfood completion rate < 80% or staging migration error > 0% at T-10 days"* (leading, actionable).

## 6. Compact Premortem Output Skeleton

1. **Objective, Deadline & Critical Path:** Sequential milestones + single-threaded DRIs.
2. **External Dependencies Table:** Deliverable, provider, due date, buffer, fallback.
3. **Top Premortem Failure Scenarios:** Past-tense scenario, likelihood/impact, preventive action now, tripwire, contingency owner.
4. **Go / Pause Checkpoints:** Explicit dates to review tripwires and adjust scope before launch.

