# Evidence Synthesis Guide

Reference standards for source evaluation, conflict resolution, and anti-cherry-picking discipline.

## 1. Source Reliability Hierarchy

| Tier | Source Type | Weight & Required Check |
| :--- | :--- | :--- |
| **Tier 1 (Highest)** | Primary specs, source code, raw logs/datasets, reproducible independent benchmarks | Verify version, test conditions, and sample size |
| **Tier 2** | Peer-reviewed studies, independent engineering postmortems, documented user reports | Check sample representativeness & generalizability |
| **Tier 3** | Reputable third-party journalism or practitioner summaries | Trace back to underlying primary source where possible |
| **Tier 4 (Lowest)** | Vendor self-benchmarks, promotional blogs, anonymous anecdotes | Flag incentive bias; never state vendor marketing claims as objective fact without independent corroboration |

## 2. Handling Leading Prompts & Conflicting Sources

- **Neutrality Rule:** If a prompt asks *"Prove X is better than Y"*, reframe your answer around **what the evidence actually supports**, including conditions where Y wins or where data is inconclusive.
- **Conflict Resolution Protocol:** When Source A and Source B disagree, do **not** average them or silently pick one. Explain *why* they differ:
  1. Different workloads or definitions (e.g., p50 vs. p99 latency; cold vs. warm cache).
  2. Different product versions or dates.
  3. Methodology flaws or vendor-tuned configurations.

## 3. Epistemic Labeling Standard

- **Verified Fact:** Directly observed in primary material with exact conditions (`[Source]`).
- **Reasoned Inference:** Logical synthesis across multiple verified facts (explicitly labeled *Inference*).
- **Unverified / Open Gap:** Claim lacking credible evidence or untested in the target context.

## 4. Benchmark & Study Red-Flag Checklist

Before trusting any quantitative comparison or external study, verify:
- **Workload representativeness:** Toy/in-memory/small dataset vs. realistic production scale, concurrency, and filtering.
- **Metric cherry-picking:** Reporting `p50` (median) while hiding `p99` tail latency, throughput collapse, or cold-start cost.
- **Version & configuration symmetry:** Comparing tuned flagship settings on Product A against out-of-the-box defaults or an outdated version of Product B.
- **Sample & selection bias:** Small `n`, self-selected survey respondents, or vendor-sponsored customer lists.

## 5. Compact Synthesis Output Skeleton

1. **Bottom-Line Assessment:** What the evidence actually supports + confidence level (High / Medium / Low).
2. **Source Quality & Conflict Summary:** Table of sources, tier/bias, and key caveats.
3. **Findings (Facts vs. Inferences):** Points of consensus vs. contradiction with exact scope conditions.
4. **Disconfirming Evidence & Limitations:** What could overturn this conclusion.
5. **What to Verify Next:** Concrete check to close remaining uncertainty.

