---
name: data-metric-spec
description: >-
  Defines formal, unambiguous KPI and metric specification contracts with exact
  formulas, numerator/denominator rules, grain, source lineage, refresh SLA, and
  anti-gaming guardrails. Use when standardizing a metric, creating a semantic
  layer spec, or resolving conflicting KPI numbers. Do not use for ad-hoc data
  analysis (data-analysis-brief) or incident triage (data-anomaly-triage).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [data, metrics, kpi, semantic-layer, dbt, data-contracts, analytics]
---

# Metric Specification Contract SOP

Turn ambiguous KPI names into single-source-of-truth metric contracts so every dashboard, team, and query produces identical numbers.

## Preconditions

- A metric or KPI name, business intent, or conflicting metric definitions exist.
- Domain context or warehouse/event sources are known (or gaps can be flagged).

## Workflow

1. **Lock business intent and decision linkage**
   - Define what decision or health signal the metric measures, who owns it, and why it is not a pure vanity count.

2. **Specify the exact mathematical formula and edge rules**
   - Write unambiguous numerator, denominator, unit/precision, aggregation type (ratio, average, distinct count, cohort window), and zero-denominator handling (`NULL` vs `0`).
   - State explicit inclusion/exclusion filters: test/internal accounts, bots, refunds/chargebacks, trial users, deleted records, incomplete time windows.

3. **Define grain, valid dimensions, and attribution window**
   - Specify entity grain (user, workspace, session, order), timestamp field + timezone (`UTC`), and attribution/cohort rules.
   - Note which dimensions can slice the metric safely (and where non-additive metrics like distinct counts cannot simply be summed across slices).

4. **Document source lineage, freshness SLA, and reconciliation**
   - Name authoritative upstream tables/events, refresh cadence, acceptable latency, and automated data-quality assertions (uniqueness, null threshold, reconciliation tolerance).

5. **Pair with anti-gaming guardrail metrics**
   - Identify how the metric could be gamed (Goodhart's Law) and lock 1–2 counter-metrics that protect quality.

## Load On Demand

Read [Metric Contract Template](./references/metric-contract-template.md) when drafting a semantic-layer specification, resolving conflicting dashboard definitions, or setting QA checks.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Formula, numerator, denominator, zero-division, and exclusion rules leave zero room for two analysts to compute different numbers.
- [ ] Entity grain, canonical timestamp/timezone, and non-additive slicing limits are explicit.
- [ ] Authoritative source lineage, owner, and refresh/QA SLA are specified (or open gaps assigned).
- [ ] Anti-gaming guardrail metric(s) are paired with the KPI.

## Failure Modes to Avoid

- Defining a metric purely in prose ("active users") without exact event criteria, window, and bot/internal filtering.
- Allowing teams to sum distinct-user daily metrics into weekly/monthly totals (non-additive rollup bug).
- Omitting refunds, cancellations, or failed transactions from revenue/conversion definitions.
- Creating a KPI with no counter-metric (e.g., optimizing ticket closure speed without customer-reopen rate).
