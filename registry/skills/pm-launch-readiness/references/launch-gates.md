# Cross-Functional Launch Gates

Reference checklist for Go / No-Go product launch reviews, scaled by release blast radius.

## 1. Risk-Tiered Launch Sizing

| Tier | Examples | Required Gates |
| :--- | :--- | :--- |
| **Low Risk** | Copy tweak, internal tool, opt-in minor UI polish | Telemetry check, quick flag/revert path, brief release note |
| **Medium Risk** | New user-facing workflow, API addition, self-serve feature | Full instrumentation, phased flag ramp, support FAQ + docs, D+7 check |
| **High Risk** | Pricing/billing change, auth/permissions, data migration, default flow overhaul | All gates below + formal Go/No-Go sign-off, war-room DRI, legal/security approval, tested rollback drill |

## 2. Go / No-Go Gate Matrix

| Track | Must Verify Before Traffic Ramp | Owner |
| :--- | :--- | :--- |
| **Analytics & Monitoring** | Events tested end-to-end; primary + guardrail dashboard live; alerts routed | PM / Data |
| **Engineering & Reliability** | Feature flag default verified; rollback/kill-switch tested; load/rate-limit headroom checked | Eng DRI |
| **Support & Docs** | Help center updated; internal troubleshooting macro/known issues published; escalation path clear | Support / Docs |
| **Customer & GTM** | Eligibility/entitlements accurate; migration notice sent for breaking UX; sales FAQ aligned | GTM / PMM |
| **Risk & Compliance** | Privacy/PII, terms, accessibility, and billing edge cases signed off (if applicable) | Legal / Sec |

## 3. Rollback Trigger Template

Pre-agree these numbers before enabling traffic:
- **Immediate Halt / Revert if:**
  - Critical flow error rate increases by `> X%` or exceeds `Y%` absolute for `> 15 min`.
  - P95 latency exceeds SLA by `> Z ms`.
  - Billing/data-integrity/auth defect occurs (any count = immediate halt).
  - Support ticket volume on affected flow spikes `> 2x` baseline.

## 4. Post-Launch Review Agenda (Day +7 / Day +30)

1. Compare actual primary + guardrail metrics against PRD targets.
2. Review support tickets, bug counts, and qualitative friction.
3. Decide: **Keep 100%**, **Iterate v1.1**, or **Deprecate/Roll back**.
