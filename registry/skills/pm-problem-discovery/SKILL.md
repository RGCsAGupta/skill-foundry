---
name: pm-problem-discovery
description: >-
  Guides product problem framing, opportunity mapping, four-risk auditing, and
  riskiest-assumption testing before writing specs or code. Use when exploring
  a user problem, validating a product idea, assessing opportunity fit, or
  defining discovery plans. Do not use for writing finalized PRDs
  (pm-prd-brief) or engineering system architecture (sdlc-spec-design).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [product, discovery, marty-cagan, teresa-torres, ost, four-risks, pm]
---

# Product Problem Discovery SOP

Frame the target user outcome, surface hidden assumptions across all four product risks, and design fast validation before committing engineering capacity.

## Preconditions

- A problem area, customer pain signal, business outcome, or raw feature request exists.
- Available context (notes, research, analytics, or user prompt) is accessible.

## Workflow

1. **Reframe output requests into target outcomes**
   - Identify who the target user/segment is, the job or pain point, and the measurable customer or business outcome—not just the proposed feature.
   - Separate verified evidence (observed usage, quotes, support data) from unverified hypotheses.

2. **Map the opportunity space before picking one solution**
   - Break the broad outcome into distinct user opportunities or friction points.
   - Generate at least two credible solution directions (including lightweight/non-software options) rather than locking onto the first idea.

3. **Audit Marty Cagan's Four Big Risks**
   - Evaluate Value (will users adopt/pay?), Usability (can users figure it out?), Feasibility (can we build/maintain it within constraints?), and Viability (does it work for legal, finance, support, GTM?).

4. **Decompose into testable assumptions and pick RATs**
   - List the implicit assumptions each option depends on; rank them by impact-if-wrong and lack of evidence.
   - Propose Riskiest Assumption Tests (RATs)—lightweight prototypes, fake doors, data checks, or concierge runs—that falsify the riskiest assumption cheaply.

5. **Define clear continue/pivot/stop signals**
   - State what evidence would validate moving to a PRD vs. pivoting or dropping the idea.

## Load On Demand

Read [Discovery Frameworks & Risk Rubric](./references/discovery-frameworks.md) when mapping Opportunity Solution Trees, classifying Cagan's 4 risks, or selecting Riskiest Assumption Test patterns.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Target user segment, problem evidence, and desired outcome are stated separately from any proposed solution.
- [ ] Verified facts are explicitly distinguished from unverified assumptions.
- [ ] All four risks (value, usability, feasibility, viability) are evaluated.
- [ ] The riskiest assumptions have concrete, low-cost falsification tests with pass/fail thresholds.

## Failure Modes to Avoid

- Accepting a stakeholder's solution ("build an AI dashboard") as the problem statement.
- Fabricating user quotes, conversion baselines, or market numbers when evidence is missing.
- Testing an entire polished feature instead of isolating the single riskiest assumption.
- Skipping viability/feasibility constraints (privacy, cost, latency, support load) until build time.
