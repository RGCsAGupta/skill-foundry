---
name: gtm-positioning-brief
description: >-
  Creates grounded product positioning and B2B messaging using April Dunford's
  ordered 5-step sequence (competitive alternatives, unique attributes, value,
  best-fit ICP, market category) plus proof-backed messaging gates. Use for
  positioning, landing-page strategy, or sales narratives. Do not use for
  release changelogs (gtm-release-comms) or UI microcopy (ux-copy-audit).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [gtm, positioning, messaging, april-dunford, b2b, icp, marketing]
---

# Product Positioning & Messaging SOP

Establish clear, defensible market positioning in strict dependency order before writing headlines, pitch copy, or taglines.

## Preconditions

- Product capabilities, target customers, or a messaging request are provided.
- Missing facts about competitors, proof points, or product reality must be flagged—never invented.

## Workflow

1. **Execute April Dunford's 5 components in strict order**
   - **1. Competitive Alternatives:** Identify what best-fit buyers actually use today if you disappeared (spreadsheets, manual workarounds, status quo, or named competitors).
   - **2. Unique Attributes:** List concrete capabilities you have that those alternatives lack (verified product reality only).
   - **3. Value ("So What?"):** Translate each unique attribute into measurable buyer outcomes (time, cost, risk, revenue) rather than feature specs.
   - **4. Best-Fit Target Customer (ICP):** Define the specific buyer/organization traits that care deeply about that exact value—not "everyone."
   - **5. Market Category:** Pick the market frame that makes your unique value immediately obvious to that ICP.

2. **Ban buzzwords and unverified superlatives in messaging**
   - Reject vague claims ("revolutionary", "next-gen AI platform", "best-in-class", "seamless") unless backed by concrete differentiation and measurable proof.
   - Replace invented benchmarks or customer metrics with `[PROOF NEEDED: ...]` placeholders.

3. **Build the downstream messaging hierarchy**
   - Draft: (a) sharp positioning summary, (b) alternative-contrast headline + subhead, (c) 3 value pillars mapped to unique capabilities + proof points, and (d) top buyer objections with honest responses.

4. **Check persona alignment**
   - Distinguish the **champion/end-user** value (daily workflow speed/pain relief) from the **economic buyer** value (ROI, compliance, risk reduction).

## Load On Demand

Read [April Dunford Positioning Guide](./references/dunford-positioning-guide.md) when translating technical features into buyer value, stress-testing market categories, or auditing messaging copy.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] All 5 positioning steps are derived in order starting from real competitive/status-quo alternatives.
- [ ] Every value pillar ties to a concrete unique capability and verifiable proof (or explicitly marks `[PROOF NEEDED]`).
- [ ] Zero unsubstantiated buzzwords or fabricated metrics/testimonials appear in final messaging.
- [ ] Best-fit ICP criteria explicitly define who is *and is not* a strong fit.

## Failure Modes to Avoid

- Starting with a buzzword category or tagline ("next-gen AI platform") before identifying competitive alternatives and concrete differentiation.
- Claiming "10x faster" or inventing ROI stats without supplied evidence.
- Positioning for "all teams/companies" instead of sharpening the best-fit ICP who feels the acute pain.
- Confusing feature lists ("SOC2 + RAG + webhooks") with customer value outcomes.
