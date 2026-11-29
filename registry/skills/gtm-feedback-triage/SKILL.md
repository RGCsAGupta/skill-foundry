---
name: gtm-feedback-triage
description: >-
  Synthesizes sales call notes, support tickets, and churn reasons by separating
  underlying customer problems from requested features, weighted by segment,
  revenue impact, and frequency. Use for Voice-of-Customer (VoC) and field
  feedback triage. Do not use for structured usability testing
  (ux-research-synthesis) or broad desk research (research-synthesis).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [gtm, voc, customer-feedback, sales-notes, support-triage, churn]
---

# Voice-of-Customer Feedback Triage SOP

Convert noisy field notes, tickets, and lost-deal logs into segment-weighted product and GTM signals without falling for the loudest-customer trap.

## Preconditions

- Raw sales notes, support tickets, churn logs, NPS verbatims, or customer requests are provided.
- Target product/ICP context is noted (or missing segment metadata is flagged).

## Workflow

1. **Normalize raw entries and preserve source attribution**
   - Group entries with exact counts and segment/tier context (enterprise vs. self-serve, active vs. churned vs. lost deal) without inventing missing revenue or account totals.

2. **Separate Underlying Problem from Requested Solution**
   - For every item, record: (a) what the customer asked for ("add PDF export"), and (b) the underlying workflow bottleneck ("needs board-ready summary for non-licensed execs").

3. **Weight signals by ICP fit, severity, and breadth**
   - Distinguish: **ICP blocker / churn driver** vs. **non-ICP edge request** vs. **messaging/enablement gap** (capability already exists, customer couldn't find or understand it).

4. **Check for counter-signals and selection bias**
   - Note when a request comes from one vocal account, an unqualified segment, or conflicts with core product simplicity.

5. **Route each theme to the right owner**
   - Categorize actionable takeaways into **Product/Design Discovery**, **Existing-Feature Enablement / Docs**, **Bug / Reliability Fix**, or **Explicitly Decline / Monitor** with rationale.

## Load On Demand

Read [VoC Triage Framework](./references/voc-triage-framework.md) when weighting conflicting segments, separating enablement gaps from build requests, or formatting executive VoC digests.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Every theme separates the customer's stated feature request from the underlying problem.
- [ ] Signal counts and segment/revenue context match the input data (no fabricated numbers).
- [ ] Enablement/docs/positioning gaps are separated from genuine product gaps.
- [ ] Loud-single-account bias and non-ICP requests are explicitly flagged.

## Failure Modes to Avoid

- Building a literal list of requested features ("top 10 requested buttons") instead of diagnosing root workflows.
- Treating 5 tickets from non-paying/non-ICP users equal to 5 enterprise churn drivers.
- Ignoring "missing feature" complaints that are actually UX discoverability or sales-positioning gaps.
- Extrapolating exact ARR impact when account values weren't supplied in the inputs.
