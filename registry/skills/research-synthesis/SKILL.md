---
name: research-synthesis
description: >-
  Synthesizes multi-source research, documentation, benchmarks, and conflicting
  reports using primary-source ranking, strict fact-vs-inference separation, and
  mandatory disconfirming evidence checks. Use when comparing sources or
  answering complex factual/strategic questions. Do not use for user usability
  interviews (ux-research-synthesis) or sales/support ticket triage
  (gtm-feedback-triage).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [research, synthesis, fact-checking, primary-sources, benchmarks, epistemics]
---

# Evidence-Based Research Synthesis SOP

Distill multi-source inputs into accurate, traceable conclusions without cherry-picking, vendor bias, or blending verified facts with speculation.

## Preconditions

- Multiple documents, articles, benchmarks, notes, or search results to synthesize (or a leading claim to verify).
- Research question or decision context is defined.

## Workflow

1. **Rank sources by independence, recency, and incentives**
   - Classify each source: Primary/empirical (code, raw data, peer-reviewed/reproducible benchmark, official spec) vs. Secondary/marketing (vendor blog, promotional claim, undated opinion).
   - Flag conflicts of interest (e.g., vendor benchmarks favoring their own product) and methodology limits (tiny sample, synthetic workload, stale version).

2. **Extract claims with explicit attribution and scope conditions**
   - Record what each source *actually* claims alongside its exact conditions (hardware, dataset, version, cohort)—never drop qualifying caveats to make a soundbite cleaner.

3. **Actively gather disconfirming and conflicting evidence**
   - Do not optimize to confirm a leading prompt ("Prove X is 3x faster"). Surface counter-benchmarks, failure reports, edge cases, and unresolved contradictions.

4. **Strictly separate Verified Facts, Inferences, and Unknowns**
   - Label directly observed/cited facts separately from reasoned inferences and open gaps where evidence is insufficient.

5. **Deliver a balanced, decision-ready synthesis**
   - Lead with the substantiated conclusion (or "insufficient / mixed evidence"), explain where sources agree vs. diverge and why, and cite exact sources for every material claim.

## Load On Demand

Read [Evidence Synthesis Guide](./references/evidence-synthesis-guide.md) when resolving contradictory sources, auditing benchmark validity, or structuring complex comparative matrices.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Every material claim traces to a named source with relevant scope/conditions preserved.
- [ ] Vendor/promotional bias and methodology limitations are explicitly flagged.
- [ ] Disconfirming or contradictory evidence is included rather than omitted.
- [ ] Verified facts, inferences, and unresolved unknowns are clearly separated.

## Failure Modes to Avoid

- Accepting a leading user premise ("prove X is best") and hiding contradictory evidence.
- Treating vendor marketing blogs and reproducible benchmarks as equal weight.
- Stripping away critical caveats (e.g., "only on cached reads") when summarizing a number.
- Blending verified quotes with unverified extrapolation in the same sentence.
