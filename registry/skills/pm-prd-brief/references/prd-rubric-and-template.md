# PRD Rubric & One-Pager Template

Reference guide for writing high-signal PRDs that align product, design, engineering, and GTM without waterfall bloat.

## 1. Compact PRD / Product One-Pager Template

```markdown
# [Feature / Initiative Name]
**Owner:** [Name] | **Status:** Draft / Review / Approved | **Target Audience:** [Segment]

## 1. Problem & Evidence
- **Who & Pain:** [Specific segment + friction]
- **Evidence:** [Observed metrics, tickets, interview counts — mark assumptions explicitly]
- **Why Now:** [Trigger, strategic tie-in, or cost of delay]

## 2. Goals & Non-Goals
- **Goals (Measurable):**
  1. [Outcome + baseline -> target]
- **Non-Goals (Explicitly Out of Scope for v1):**
  - [Deferred capability + why]

## 3. User Experience & Functional Requirements
- **Entry Point & Happy Path:** [Step-by-step user flow]
- **Key Requirements (Prioritized Must / Should):**
  - `R1`: [Observable behavior + acceptance criterion]
- **Edge Cases & System States:**
  - Empty / first-use, permissions/roles, invalid input/recovery, offline/timeout, existing-user migration.

## 4. Metrics & Instrumentation
- **Primary Metric (OEC):** [Exact definition + baseline]
- **Guardrail Metrics:** [What must not degrade: errors, latency, retention, support tickets]
- **New Events Required:** [Event names + key properties]

## 5. Rollout, Dependencies & Open Questions
- **Rollout Plan:** [Feature flag / phased % / beta cohort + rollback trigger]
- **Dependencies:** [Legal, Security, Data, Support, Docs, Billing]
- **Open Questions:** [Question | Owner | Due Date]
```

## 2. Quality Checklist (Pass/Fail Before Engineering Kickoff)

| Dimension | Pass Standard | Red Flag |
| :--- | :--- | :--- |
| **Problem clarity** | Grounded in observed user behavior or flagged as a hypothesis | "Sales asked for a button" |
| **Scope discipline** | Non-goals rule out adjacent features clearly | Everything is marked "P0" |
| **Edge-case coverage** | Covers permissions, empty states, errors, and existing data migration | Only happy-path screenshots |
| **Testability** | Every requirement yields verifiable acceptance criteria | "Fast, intuitive, seamless" |
| **Metric balance** | Primary metric + counter-metric/guardrail | Only vanity top-of-funnel clicks |

## 3. Proportionality Rule

- **Small (< 1 week build):** Sections 1, 2, key acceptance criteria, and metrics only (~0.5–1 page).
- **Medium/Large (multi-week or cross-team):** Full 5-section brief plus linked design mocks and engineering RFC (`sdlc-spec-design`).
