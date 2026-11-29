# Anomaly Diagnostic Tree

Ordered playbook for separating instrumentation failures, pipeline breaks, mix shifts, and true product regressions.

## 1. Layer-by-Layer Triage Sequence

| Step | Layer | Diagnostic Check | Signature Pattern |
| :--- | :--- | :--- | :--- |
| **1** | **BI / Reporting** | Raw warehouse query vs. chart; check trailing incomplete UTC day & dashboard filters | Chart shows drop, raw table for completed days is normal |
| **2** | **Blast Radius** | Break out numerator & denominator by `platform`, `app_version`, `country`, `channel` | Drop isolated to `iOS v4.12` or `paid_social` traffic surge |
| **3** | **Instrumentation** | Check event volume, null properties, ad-blocker/consent changes, recent client releases | Server/payment records normal while client click event dropped to 0 (or 2x) |
| **4** | **ETL / Warehouse** | Check job run status, max `updated_at`, duplicate keys, recent SQL/dbt merges | Sudden flatline at exact ETL schedule hour or row count drops 50–100% |
| **5** | **External & Mix** | Check paid campaign spend, bot user-agents, holidays, outages, segment share shifts | Each segment rate is flat/up while blended rate drops (Simpson's Paradox) |
| **6** | **Product / Pricing** | Correlate onset timestamp with feature flag ramps, experiments, error logs, support tickets | Server errors / checkout failures / tickets spike simultaneously with metric drop |

## 2. Numerator vs. Denominator Triage Matrix

- **Numerator drops, Denominator steady:** Real conversion failure OR broken downstream conversion tracking event.
- **Numerator steady, Denominator spikes:** Bot/crawler traffic, aggressive top-of-funnel ad campaign, or duplicate session logging.
- **Both drop to near zero:** Pipeline stall, site outage, or broken entry-point tracking.
- **Both spike 2x:** Double-fired tracking SDK or duplicated join in transformation model.

## 3. Corroboration Principle

Never rely on one telemetry stream alone during an incident:
- **Signup drop?** Cross-check `users` database table creations vs. frontend `signup_completed` event.
- **Revenue drop?** Cross-check payment processor settled charges vs. warehouse order table.
- **Engagement drop?** Cross-check API request logs vs. client analytics events.

## 4. Triage Output Skeleton

1. **Incident Snapshot:** Metric, onset time, magnitude, numerator vs. denominator behavior.
2. **Blast Radius:** Affected vs. unaffected segments.
3. **Root Cause Evidence (or Ranked Hypotheses + Next Queries):** What each layer showed.
4. **Immediate Action & Prevention:** Fix, backfill/chart annotation, and automated monitor to add.
