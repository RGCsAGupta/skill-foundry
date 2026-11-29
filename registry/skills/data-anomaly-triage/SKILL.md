---
name: data-anomaly-triage
description: >-
  Diagnoses sudden KPI spikes, drops, or dashboard discrepancies in strict
  diagnostic order: BI/query check, dimension blast radius, instrumentation,
  ETL/schema drift, external/mix shifts, and product releases. Use when
  investigating unexpected metric movements. Do not use for application runtime
  bugs (sdlc-debug) or planned historical exploration (data-analysis-brief).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [data, anomaly-triage, kpi, observability, etl, telemetry, analytics]
---

# KPI Anomaly Triage SOP

Isolate whether a sudden metric shift is a reporting artifact, broken pipeline, traffic mix shift, or real user-behavior change—before triggering panic rollbacks.

## Preconditions

- A KPI spike, drop, flatline, or automated data-alert symptom is observed.
- Metric name, timestamp of onset, and magnitude are noted (or queried first).

## Workflow

1. **Verify the anomaly at the warehouse source**
   - Rule out BI cache glitches, filter defaults, incomplete current-day data, or dashboard display bugs by checking raw warehouse counts/timestamps directly.
   - Quantify exact onset time, magnitude, and whether numerator, denominator, or both shifted.

2. **Isolate the blast radius by slicing dimensions**
   - Slice across platform (iOS/Android/Web), OS/app version, country, acquisition channel, user tier, and event source.
   - Determine if the shift is global or isolated to a specific slice or traffic mix surge.

3. **Run the ordered root-cause checklist**
   - Check in strict order of likelihood:
     1. **Tracking / Instrumentation:** Did a client release rename, drop, duplicate, or block events?
     2. **Ingestion & ETL / Schema Drift:** Did upstream syncs fail, lag, truncate, or change column/join logic?
     3. **External / Seasonality / Mix Shift:** Holidays, competitor events, bot spikes, paid campaign bursts, or weekend cycles.
     4. **Product / Experiment / Config Change:** Recent feature flags, A/B tests, pricing changes, or auth/checkout regressions.

4. **Check sibling metrics for corroboration**
   - Cross-check independent downstream signals (e.g., server logs, payment gateway totals, support tickets) to prove whether real user behavior changed or only telemetry broke.

5. **Contain, remediate, and prevent recurrence**
   - State verified root cause (or rank top remaining hypotheses with exact diagnostic queries to run next), backfill/annotate affected dates, and add an automated freshness/volume/schema alert.

## Load On Demand

Read [Anomaly Diagnostic Tree](./references/anomaly-diagnostic-tree.md) when executing layer-by-layer triage, writing diagnostic queries, or separating telemetry breaks from product regressions.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Numerator vs. denominator shift and exact onset window are isolated.
- [ ] Dimension blast radius (platform, version, channel, geo) is checked.
- [ ] Diagnostic layers (BI -> Instrumentation -> ETL -> Mix/External -> Product) are evaluated in order without jumping straight to conclusions.
- [ ] Independent corroborating signal (logs, billing, tickets) is checked to separate tracking breaks from real impact.
- [ ] Next remediation/backfill action and preventive data-quality test are specified.

## Failure Modes to Avoid

- Rolling back product code immediately when a broken analytics event or delayed ETL job caused the chart drop.
- Checking only the metric chart without inspecting numerator vs. denominator separately.
- Ignoring partial-day / timezone / pipeline-lag artifacts at the trailing edge of charts.
- Leaving unexplained historical drops unannotated so future analyses misread them as real user trends.
