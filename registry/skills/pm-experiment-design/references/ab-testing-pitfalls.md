# A/B Testing Pitfalls & Validity Checklist

Reference guide distilled from Ron Kohavi (*Trustworthy Online Controlled Experiments*).

## 1. Sample Size & Power Rule-of-Thumb Sanity Check

Before committing to an A/B test, check approximate per-variant sample size $n$ for a binary conversion rate $p$ and absolute lift $\Delta$ ($\alpha = 0.05$, power $= 80\%$):

$$n \approx \frac{16 \cdot p(1 - p)}{\Delta^2}$$

- **Example trap:** Baseline conversion $p = 0.05$, wanting to detect a $10\%$ *relative* lift ($\Delta = 0.005$):
  $$n \approx \frac{16 \times 0.05 \times 0.95}{0.005^2} \approx 30{,}400 \text{ users per variant } (60{,}800 \text{ total}).$$
  At 200 eligible users/day, that test takes **~304 days** — making an A/B test the wrong tool (use qualitative usability testing, larger-effect bets, or guardrail-only rollout instead).

## 2. Mandatory Validity Checks (Run in Order)

1. **Sample Ratio Mismatch (SRM):**
   - Compare actual variant counts to intended split (e.g., 50/50) via chi-square test ($p < 0.001$ = broken experiment). Even a "small" 52/48 drift on moderate traffic usually signals bot filtering asymmetry, trigger-logging timing bias, redirect drops, or caching bugs.
   - **Rule:** Never ship or interpret metrics from an SRM-failing test until root cause is fixed.
2. **Pre-exposure / Trigger Timing:**
   - Log assignment *at the exact eligibility trigger point*, identical across control and treatment (never after treatment-only UI renders).
3. **Twyman's Law:**
   - *"Any figure that looks interesting or different is usually wrong."* Unexpectedly huge lifts (e.g., +40% conversion) or impossible wins require telemetry and segment sanity checks first.
4. **Peeking & Optional Stopping:**
   - Checking daily and stopping on the first `p < 0.05` can inflate true false-positive rate from 5% to >25–30%. Lock fixed horizon (or proper sequential testing bounds) before launch.
5. **Multiple Comparisons:**
   - Testing 20 metrics at $\alpha = 0.05$ yields ~1 false positive by pure chance. Pre-specify **one OEC**; treat secondary slices as exploratory unless corrected.
6. **Novelty & Primacy Effects:**
   - Users click shiny new UI temporarily (novelty) or struggle briefly with moved navigation (primacy). Inspect day-over-day cohort curves over >=1–2 full weekly cycles.
7. **Network / Interference Effects:**
   - In B2B workspaces, marketplaces, or social feeds, randomize by **account/org or cluster** instead of individual user to avoid treatment leaking into control.

## 3. Pre-Committed Decision Matrix

| Outcome | Guardrails | Action |
| :--- | :--- | :--- |
| OEC statistically significant positive & stable across weeks | All green | **Ship** |
| OEC flat / inconclusive | All green | **Do not ship by default** (unless zero-maintenance simplification/bugfix agreed upfront) |
| OEC positive | Any guardrail degraded beyond threshold | **Hold / Iterate** to resolve guardrail regression |
| OEC negative or SRM failed | Any | **Kill / Fix instrumentation & re-run** |
