# Data QA & Statistical Pitfalls

Reference checklist for SQL analytics hygiene and statistical reasoning traps.

## 1. SQL & Grain QA Checklist

| Check | Failure If Skipped | Verification Query Pattern |
| :--- | :--- | :--- |
| **Primary key / grain** | Duplicate rows inflate sums & conversion denominators | `GROUP BY key HAVING COUNT(*) > 1` |
| **Join fan-out** | 1-to-many join silently doubles metrics | Compare `COUNT(*)` and `SUM(amount)` before vs. after join |
| **Safe division** | Division-by-zero crash or hidden nulls | `numerator / NULLIF(denominator, 0)` |
| **Null semantics** | `NOT IN (subquery)` drops all rows when null exists; `COUNT(*)` vs `COUNT(col)` mismatch | Use `NOT EXISTS` or explicit `COALESCE` / null audit |
| **Timezone & cutoff** | UTC vs local midnight skews daily spikes; today's partial day looks like a crash | Standardize timezone (`UTC`) and exclude incomplete trailing periods |
| **Explicit columns** | `SELECT *` breaks downstream models on schema change | Name columns explicitly; prefer readable CTEs over nested subqueries |

## 2. Classic Analytical & Statistical Traps

1. **Simpson's Paradox (Mix-Shift Illusion):**
   - *Pattern:* Overall rate falls even though **every single segment improved**, because traffic shifted heavily toward a lower-converting segment (e.g., paid mobile campaign surged from 30% to 65% of sessions).
   - *Rule:* Always report **within-segment rates + segment share** alongside the blended aggregate.
2. **Survivorship Bias:**
   - Analyzing only active/retained/converted accounts while excluding churned users hides the primary causes of failure.
3. **Denominator Drift:**
   - Comparing a metric whose denominator silently changed (e.g., including logged-out bots or new free-tier countries) invalidates period-over-period comparisons.
4. **Correlation != Causation:**
   - "Users who use Feature X retain 2x better" often reflects **power-user selection bias**, not Feature X causing retention. Control by cohort/tenure or validate via controlled experiment (`pm-experiment-design`).
5. **Base-Rate & Small-Sample Noise:**
   - Reporting "+200% growth" when moving from 1 to 3 events; always show raw counts `(3/12 vs 1/11)`.

## 3. Compact Analysis Brief Skeleton

1. **BLUF Answer:** 1–2 sentences with verified conclusion + confidence level.
2. **Scope & Definitions:** Population, window, source tables, exclusions.
3. **Segmented Evidence Table:** Overall vs. key slices + mix shares + raw `n`.
4. **QA Checks & Caveats:** What was verified, what confounders or data gaps remain.
5. **Recommended Action:** Decision or follow-up check.
