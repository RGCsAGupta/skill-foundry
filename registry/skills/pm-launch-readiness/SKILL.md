---
name: pm-launch-readiness
description: >-
  Runs a cross-functional go-live readiness gate covering telemetry QA,
  feature-flag rollback, support/docs enablement, phased rollout triggers, and
  post-launch review scheduling. Use when preparing a product feature or
  initiative for release to users. Do not use for code-level pre-merge checks
  (sdlc-verify-ship) or external marketing copywriting (gtm-release-comms).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [product, launch, go-to-market, rollout, telemetry, rollback, pm]
---

# Product Launch Readiness SOP

Verify operational, analytical, customer-facing, and rollback readiness across functions before exposing users to a release.

## Preconditions

- Feature/initiative is nearing release or staged rollout.
- Target release scope, rollout cohort, and owning functions are known (or gaps can be flagged).

## Workflow

1. **Verify telemetry and success/guardrail dashboards**
   - Confirm tracking events fire accurately in staging/pre-prod with required properties and zero PII leaks.
   - Verify primary and guardrail metric dashboards/alerts exist *before* traffic ramps up.

2. **Lock rollout stages and instant rollback triggers**
   - Define staged ramp (e.g., internal dogfood → 5% → 25% → 100% or opt-in beta) and clear soak periods.
   - Confirm a tested kill-switch / feature flag / rollback path and exact thresholds (error rate, latency, ticket spike) that trigger an immediate halt.

3. **Verify cross-functional enablement**
   - Confirm Support/Success has troubleshooting runbooks and known-limitations notes, Sales/GTM has accurate pricing/eligibility facts, and user Docs/help articles are ready.
   - Confirm Legal, Security, Privacy, or Billing sign-offs if data handling, terms, or pricing changed.

4. **Check existing-user migration and communications**
   - Verify what happens to existing workflows, permissions, saved data, and integrations on day one; schedule user notice if behavior changes disruptively.

5. **Assign launch-day DRI and post-launch review**
   - Name the launch Directly Responsible Individual (DRI), monitoring channel, and a calendar-locked post-launch review (e.g., Day +7 / Day +30) to check real outcomes vs. PRD goals.

## Load On Demand

Read [Cross-Functional Launch Gates](./references/launch-gates.md) when running a full Go/No-Go checklist or sizing gates for low-risk vs. high-risk launches.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Analytics events and guardrail dashboards are verified before public traffic.
- [ ] Phased rollout plan, rollback mechanism, and quantitative halt triggers are defined.
- [ ] Support, documentation, and compliance/billing dependencies are signed off (or explicitly waived).
- [ ] Launch DRI and post-launch metric review date are assigned.

## Failure Modes to Avoid

- Launching to 100% of users on day one with no kill-switch or monitoring dashboard.
- Shipping analytics events after launch ("we'll add tracking in v2"), losing baseline comparisons.
- Surprising customer support and account teams with customer-facing changes without runbooks.
- Marking a launch "done" on release day with zero scheduled follow-up on adoption or guardrails.
