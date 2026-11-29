---
name: data-analysis-brief
description: >-
  Guides exploratory data analysis, SQL auditing, metric QA, and quantitative
  business briefs while checking grain, join duplication, Simpson's Paradox, and
  survivorship bias. Use when answering questions from datasets or auditing
  analytics conclusions. Do not use for defining reusable KPI specs
  (data-metric-spec) or diagnosing live metric outages (data-anomaly-triage).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [data, analytics, sql, simpsons-paradox, qa, statistics]
---

# Data Analysis & QA Brief SOP

Verify data grain, join integrity, segment behavior, and statistical validity before stating any business conclusion.

## Preconditions

- A quantitative question, dataset, SQL query, or reported metric comparison is provided.
- Underlying tables, metrics, or summary numbers can be inspected (or missing granularity is flagged).

## Workflow

1. **Lock the exact decision question and scope**
   - Define the population, date range, timezone boundary, inclusion/exclusion rules, and the decision the analysis informs.

2. **Verify table grain, joins, and query hygiene**
   - Confirm each table's primary grain (user, order, event, day) before joining; check row counts pre- and post-join to prevent silent many-to-many inflation.
   - Check nulls, duplicate IDs, zero denominators (`NULLIF`), incomplete current-day/month windows, and timezone alignment.

3. **Segment before interpreting aggregates**
   - Break overall rates down by key dimensions (acquisition channel, platform, cohort, geography, plan tier) and mix share.
   - Check explicitly for **Simpson's Paradox** (aggregate trend reverses within subgroups due to mix shift) and **Survivorship Bias** (excluding churned/drop-off cohorts).

4. **Separate correlation from causation and state caveats**
   - Distinguish observational correlation from causal proof; name confounders, selection bias, and missing data.
   - Present numbers with denominators (`n` alongside `%`), uncertainty, and exact SQL/data assumptions.

5. **Deliver a BLUF brief with next decision steps**
   - Lead with the verified finding, supporting segmented table, caveats/gaps, and concrete next action (experiment, instrumentation fix, or deeper cut).

## Load On Demand

Read [Data QA & Statistical Pitfalls](./references/analysis-qa-and-pitfalls.md) when writing/auditing analytical SQL, diagnosing paradoxical aggregates, or verifying dataset edge cases.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Population, timeframe, timezone, and exclusion filters are stated explicitly.
- [ ] Grain/join integrity, nulls, duplicates, and incomplete-period cutoffs are checked (or flagged if raw data unavailable).
- [ ] Aggregates are checked across segments and mix shifts for Simpson's Paradox and survivorship bias.
- [ ] Correlation is not framed as causation; denominators and caveats accompany conclusions.

## Failure Modes to Avoid

- Accepting an aggregate rate drop/rise without checking segment rates and traffic mix shifts.
- Joining tables of different grains (e.g., daily metrics to event rows) and silently multiplying totals.
- Comparing a partial current week/month against complete prior periods.
- Reporting percentages without sample denominators or hiding data-quality caveats.
