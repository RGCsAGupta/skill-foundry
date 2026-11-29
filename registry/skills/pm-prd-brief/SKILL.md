---
name: pm-prd-brief
description: >-
  Authors crisp, evidence-backed Product Requirements Documents (PRDs) and
  one-pagers with explicit non-goals, user flows, edge cases, and primary plus
  guardrail metrics. Use when turning validated discovery into a scoped product
  spec for alignment or build handoff. Do not use for open-ended discovery
  (pm-problem-discovery) or code-level technical architecture (sdlc-spec-design).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [product, prd, spec, requirements, non-goals, guardrails, pm]
---

# Product Requirements Brief (PRD) SOP

Specify *what* problem is solved, *for whom*, *what is explicitly out of scope*, and *how success and unintended regressions are measured*.

## Preconditions

- Target user segment and problem statement exist (run `pm-problem-discovery` first if unvalidated).
- Available context, constraints, or prior decisions are provided.

## Workflow

1. **Anchor problem, evidence, and proportional scope**
   - Summarize the user problem, target persona, and evidence trail (qualitative/quantitative signals or explicitly logged assumptions).
   - Size the doc to the change: small features need a 1-page brief; cross-team initiatives get full flows and dependency mapping.

2. **Lock explicit Goals and Non-Goals**
   - State 2–4 measurable product goals.
   - Write an explicit **Non-Goals / Out of Scope** list to prevent scope creep during design and implementation.

3. **Specify user flows, requirements, and non-happy paths**
   - Map primary end-to-end journeys and numbered functional requirements (what the product must do, not premature code internals).
   - Explicitly cover permissions, empty states, validation/error recovery, latency/scale expectations, and backward compatibility.

4. **Pair Primary Metrics with Guardrail Metrics**
   - Define the primary outcome metric with baseline (or "TBD — instrument before launch") and target.
   - Require at least one **guardrail metric** (latency, error rate, support load, retention, or cannibalization) that must not degrade.

5. **Document dependencies, rollout, and open questions**
   - Identify cross-team dependencies (legal, data, support, billing, infra), rollout approach (flag/phased), and unresolved decisions with owners.

## Load On Demand

Read [PRD Rubric & One-Pager Template](./references/prd-rubric-and-template.md) when structuring a full PRD, drafting acceptance criteria, or checking completeness across edge cases.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Problem statement includes real evidence or explicitly marks assumptions as unverified.
- [ ] Explicit **Non-Goals** section draws clear scope boundaries.
- [ ] Requirements include permissions, empty/error states, and backward-compatibility impact.
- [ ] Primary success metric is paired with concrete guardrail metrics and tracking needs.
- [ ] Open questions and cross-functional dependencies have named owners or next steps.

## Failure Modes to Avoid

- Turning a PRD into a wish-list of solutions with zero problem evidence or non-goals.
- Dictating low-level implementation details instead of clear user outcomes and constraints.
- Defining vague success criteria ("improve UX") or omitting guardrail metrics.
- Leaving edge cases (permissions, migration of existing users, failure states) to be discovered mid-sprint.
