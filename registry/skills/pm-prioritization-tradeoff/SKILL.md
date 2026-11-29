---
name: pm-prioritization-tradeoff
description: >-
  Structures roadmap prioritization, scope cuts, and product investment
  tradeoffs using explicit decision criteria, opportunity cost, reversibility,
  and assumption sensitivity. Use when ranking backlog items, deciding what to
  cut, or comparing competing product bets. Do not use for binary architectural
  or organizational RFCs (ops-decision-memo).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [product, prioritization, roadmap, tradeoffs, opportunity-cost, rice, pm]
---

# Product Prioritization & Tradeoff SOP

Replace arbitrary scoring tables with explicit criteria, real opportunity cost, and sensitivity checks on the assumptions driving the ranking.

## Preconditions

- Two or more competing initiatives, features, or scope cuts need ranking under constrained capacity.
- Strategic goal or capacity constraint is stated (or inferable from context).

## Workflow

1. **Lock the objective and binding constraint first**
   - State the primary outcome being optimized this cycle and the scarcest constraint (engineering weeks, design bandwidth, compliance deadline, customer retention).

2. **Compare concrete candidates on common criteria**
   - Evaluate every candidate against expected impact on the objective, confidence/evidence strength, effort/complexity, strategic sequencing (enabler value), and risk.
   - Keep confidence grounded in real evidence (avoid inflating guesses into false numerical precision).

3. **Force explicit opportunity cost ("What gets delayed or cut?")**
   - Never recommend "do all of them." Explicitly state what falls below the line if Candidate A is funded, and the cost of delaying the runner-up.

4. **Stress-test assumption sensitivity and reversibility**
   - Identify the single assumption most likely to flip the ranking if wrong; check whether a cheap discovery test can validate it before committing.
   - Note which bets are easily reversible vs. lock-in commitments.

5. **Deliver an actionable stack rank with decision triggers**
   - Provide: **Do Now**, **Validate/Sequence Next**, and **Defer/Drop** (with the specific condition that would promote a deferred item later).

## Load On Demand

Read [Tradeoff & Scoring Guardrails](./references/tradeoff-frameworks.md) when choosing between comparison methods (Cost of Delay, RICE-with-evidence, MoSCoW scope cuts) or auditing score manipulation.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Binding constraint and primary optimization goal are stated upfront.
- [ ] Every candidate's impact estimate separates verified evidence from guesswork.
- [ ] Explicit opportunity cost (what is NOT built) is named.
- [ ] Sensitivity check identifies which assumption would change the ranking.
- [ ] Output ends with concrete Do Now / Sequence / Defer buckets and revisit triggers.

## Failure Modes to Avoid

- Treating fabricated RICE/WSJF numbers (arbitrary "Impact = 3, Confidence = 80%") as objective truth.
- Prioritizing everything as P0/Must-Have without naming what is cut.
- Ignoring Cost of Delay, sequencing dependencies, or ongoing maintenance drag.
- Confusing stakeholder loudness or recency with customer-wide impact.
