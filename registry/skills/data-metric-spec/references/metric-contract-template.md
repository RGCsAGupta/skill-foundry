# Metric Contract Template

Standard specification schema compatible with semantic layers (e.g., dbt MetricFlow, Cube, LookML) and cross-team KPI catalogs.

## 1. Metric Contract Schema

```markdown
### Metric ID: `<snake_case_unique_name>`
- **Display Name:** [Human-readable title]
- **Owner / Steward:** [Team + Role]
- **Business Purpose:** [What decision this informs]

#### Formula & Logic
- **Type:** Ratio / Count Distinct / Sum / Cohort Rate
- **Formula:** `numerator / NULLIF(denominator, 0)`
- **Numerator:** [Exact event/rows + conditions]
- **Denominator:** [Exact base population + conditions]
- **Canonical Timestamp & Timezone:** `[column_name]` in `UTC`
- **Exclusions:** [Internal staff, QA/test orgs, bots, refunded/voided, deleted]
- **Incomplete-Window Rule:** [e.g., exclude current partial UTC day / wait 24h attribution]

#### Grain, Slicing & Rollups
- **Entity Grain:** [e.g., `workspace_id` per UTC calendar day]
- **Allowed Slice Dimensions:** [plan_tier, country, platform]
- **Rollup Warning:** [e.g., Non-additive across time/dimensions—recompute `COUNT(DISTINCT)` from base grain]

#### Lineage, SLA & Quality Tests
- **Upstream Source(s):** `prod.core.<table_a>`, `prod.events.<event_b>`
- **Refresh Cadence & SLA:** [e.g., Daily by 06:00 UTC]
- **Required QA Checks:** [Unique key, null rate <0.1%, denominator >0, finance reconciliation +/-0.5%]

#### Guardrails (Anti-Gaming / Goodhart's Law)
- **Counter-Metrics:** [e.g., Churn rate, error rate, refund rate]
```

## 2. Common Ambiguities to Resolve Upfront

- **Calendar vs. Rolling Window:** Is "MAU" trailing 28/30 days or calendar month?
- **Gross vs. Net:** Does revenue include discounts, taxes, refunds, or failed renewals?
- **User vs. Account:** Does 10 users inside 1 enterprise account count 10 times or 1 time?
- **Timezone Cutoffs:** Do finance and product dashboards use identical day boundaries?
