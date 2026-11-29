---
name: gtm-release-comms
description: >-
  Turns technical changelogs, PRs, and feature specs into customer-facing
  release communications, breaking-change migration guides, rollout notices, and
  internal sales/support FAQs. Use when announcing shipped changes externally or
  internally. Do not use for core positioning strategy (gtm-positioning-brief)
  or internal go-live gating (pm-launch-readiness).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [gtm, release-notes, changelog, enablement, migration-guide, communications]
---

# Release Communications & Enablement SOP

Translate shipped engineering work into clear customer value, accurate eligibility/rollout details, and zero-surprise migration guidance.

## Preconditions

- A changelog, PR summary, feature spec, or release scope exists.
- Target customer audience (end users, admins, developers) and rollout status are known (or missing details are flagged).

## Workflow

1. **Verify exact shipped scope, eligibility, and timing**
   - Separate what is live for all users vs. gated by plan tier, beta flag, region, or admin opt-in.
   - Never promise unshipped roadmap dates or exaggerate capabilities beyond verified release facts.

2. **Lead with customer impact, not internal implementation**
   - Translate technical bullets ("migrated worker queue to async batching") into observable user benefit ("CSV exports over 10k rows now complete in background without timing out").

3. **Call out breaking changes and migration steps prominently**
   - If behavior, API contracts, permissions, defaults, or pricing change, surface a high-visibility **Action Required / Breaking Change** block with exact deadlines and step-by-step migration instructions.

4. **Produce internal Sales & Support FAQ**
   - Equip customer-facing teams with: who gets it, how to enable/configure, known limitations, and how to handle likely objections or troubleshooting questions.

5. **Check clarity and verification gaps**
   - Flag any missing documentation links, exact rollout dates, or plan-tier eligibility rules that must be confirmed before publishing.

## Load On Demand

Read [Release Comms Checklist](./references/release-comms-checklist.md) when formatting multi-audience release notes, breaking-change notices, or sales/support battlecards.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Customer-facing copy leads with concrete user value rather than internal code mechanics.
- [ ] Plan eligibility, rollout status, and prerequisites are accurate with zero overclaiming.
- [ ] Breaking changes or workflow shifts include explicit deadlines and step-by-step migration guidance.
- [ ] Internal Support/Sales FAQ covers enablement, limits, and edge cases; unconfirmed details are flagged.

## Failure Modes to Avoid

- Publishing raw git commit logs ("refactor fooHandler, bump dep") directly to customers.
- Burying a breaking change or required admin migration at the bottom of marketing hype.
- Claiming "now available to everyone" when a feature is enterprise-only or behind an opt-in beta.
- Leaving Support with no known-limitations list or fallback steps on launch day.
