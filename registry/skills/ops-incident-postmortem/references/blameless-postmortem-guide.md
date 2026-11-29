# Blameless Postmortem Guide

Reference guide distilled from Google SRE (*Postmortem Culture: Learning from Failure*).

## 1. Core Blameless Axiom

If an operator pushed a bad config, ran a destructive script, or misread a chart, **the system lacked guardrails, validation, or safe defaults**. Fixing the system protects everyone permanently; blaming people hides future failures.

## 2. Standard Postmortem Template

```markdown
# Postmortem: [Incident Title]
**Date:** YYYY-MM-DD | **Severity:** SEV-X | **Duration:** [Start UTC – Resolved UTC]
**TTD (Time to Detect):** [X min] | **TTM (Time to Mitigate):** [Y min] | **Authors:** [Names]

## 1. Summary & Quantified Impact
[2-3 sentences: what broke, % or count of users/requests affected, financial/SLA/data impact, what resolved it.]

## 2. Root & Contributing Causes
- **Trigger:** [Direct technical event]
- **Systemic Root Causes:** [Why safeguards didn't block, isolate, or auto-recover]
- **Contributing Factors:** [Monitoring blind spot, stale runbook, retry storm, missing rate limit]

## 3. Verified Timeline (UTC)
| Time (UTC) | Event / Observation | Source |
| :--- | :--- | :--- |
| HH:MM | [Trigger/change deployed] | [Deploy log / gap] |
| HH:MM | [First user impact / alert fired] | [Metric / ticket] |
| HH:MM | [Mitigation applied -> service recovered] | [Incident channel] |

## 4. Detection, Mitigation & What Went Well
- **Went Well:** [...]
- **Went Poorly / Where We Got Lucky:** [...]

## 5. Corrective Action Items
| Type | Concrete Action | Verification Criteria | Priority | Owner | Target Date |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Prevent** | Add CI schema check rejecting null X | Tested failing PR blocked in CI | P0 | `@owner` | YYYY-MM-DD |
| **Detect** | Alert when 5xx >1% for 3m | Synthetic alert test delivered | P1 | `@owner` | YYYY-MM-DD |
| **Mitigate** | One-click feature flag rollback script | Rollback drill <60s in staging | P1 | `@owner` | YYYY-MM-DD |
```

## 3. Action-Item Quality Test

Reject any action item that uses words like **"remember to"**, **"be careful"**, **"remind team"**, or **"improve X"** without a concrete engineering, process, or tooling artifact.
