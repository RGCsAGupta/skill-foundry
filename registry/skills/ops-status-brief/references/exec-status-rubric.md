# Executive Status Rubric

Reference standards for crisp BLUF reporting and anti-watermelon status discipline.

## 1. Objective RAG Rating Criteria

| Status | Schedule / Scope / Outcome Reality | Required Action |
| :--- | :--- | :--- |
| **GREEN** | Committed milestone & quality bar on track; minor risks absorbed within buffer | Normal execution; no escalation needed |
| **YELLOW** | Threat to committed date, scope, or KPI, **but** team holds a credible recovery plan | State recovery milestone + date when status returns to Green (or escalates to Red) |
| **RED** | Committed date/KPI will miss without external unblock, scope cut, or resource shift | Must include explicit **Decision / Escalation Needed** with owner & deadline |

*Anti-Watermelon Rule:* Two consecutive "Yellow" updates with no recovery delta automatically escalate to **Red**.

## 2. Compact Executive Status Template

```markdown
# [Initiative Name] — Status Update ([YYYY-MM-DD])
**Overall Health:** [GREEN / YELLOW / RED] *(Prev: [Status])* | **DRI:** [Name] | **Target Launch:** [Date] *(Baseline: [Date])*

## BLUF
[2-3 sentences: current health, biggest change since last update, and headline ask or "No escalations needed."]

## Decisions / Unblocks Needed Now
- **[Decision/Unblock]:** Needed from `@owner` by `[Date]` — impact if delayed: `[Consequence]`. *(Write "None" if Green).*

## Milestones & Metrics vs. Plan
| Milestone / KPI | Target | Current / Forecast | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| [Milestone 1] | [Date] | [Done / Forecast] | [G/Y/R] | [Concrete outcome] |

## Top Risks & Mitigations
- **[Risk]:** [Impact] -> Mitigation: [Action + Owner + Date].
```

## 3. Activity vs. Outcome Translation

- **Weak:** *"Had 4 meetings with Security and worked on API integration."*
- **Strong:** *"Security threat model approved; API sandbox integration 80% complete (blocking item: webhook secret provisioning due Wed)."*
