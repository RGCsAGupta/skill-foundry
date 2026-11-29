---
name: ops-decision-memo
description: >-
  Authors narrative decision memos and RFCs with explicit tenets, three or more
  real options (including do-nothing), reversibility classification, tradeoffs,
  dissenting risks, and a single owner. Use for architectural, vendor, build-vs-buy,
  or strategic decisions. Do not use for backlog ranking
  (pm-prioritization-tradeoff) or detailed code specs (sdlc-spec-design).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [ops, decision-memo, rfc, architecture-decision, tradeoffs, leadership]
---

# Decision Memo & RFC SOP

Force clear strategic or architectural choices by comparing genuine alternatives, reversibility, costs, and failure modes before committing.

## Preconditions

- A consequential decision, proposal, vendor choice, or architectural fork needs alignment.
- Relevant constraints, context, or stakeholder preferences are available (flag missing data explicitly).

## Workflow

1. **Frame the exact decision, deadline, and guiding tenets**
   - State the single decision required, decision owner, approvers, and decision deadline.
   - Define 2–4 explicit decision tenets (e.g., optimize for reliability over cost, minimize lock-in) so options are judged consistently.

2. **Classify reversibility (Two-Way vs. One-Way Door)**
   - Mark whether the decision is easily reversible (decide fast, monitor) or high lock-in/irreversible (database/API contracts, rewrites, vendor migration) requiring deep validation.

3. **Generate at least three credible options including Status Quo**
   - Always evaluate **Option A: Do Nothing / Defer / Incremental Path** alongside the proposed path and at least one alternative.
   - Compare options uniformly across cost, timeline, operational complexity, lock-in, and second-order risks.

4. **State the recommendation and steelman dissenting arguments**
   - Give a crisp BLUF recommendation grounded in the tenets and evidence.
   - Include an explicit **FAQ / Dissenting Risks** section answering the strongest counterarguments and defining what would reverse the choice.

5. **Define execution milestones and ownership**
   - Name a single Directly Responsible Individual (DRI), immediate next steps, and review/exit criteria if treated as a staged bet.

## Load On Demand

Read [Decision Memo Template & Door Rubric](./references/decision-memo-template.md) when structuring an executive 1-to-6-page memo, build-vs-buy comparison, or architectural RFC.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Exact decision, owner, and deadline are stated upfront.
- [ ] Reversibility (two-way vs. one-way door) is explicitly classified.
- [ ] At least 3 real options (including status quo / incremental path) are compared on shared criteria.
- [ ] Strongest counterarguments / FAQ risks and exit triggers are addressed honestly.

## Failure Modes to Avoid

- Writing a single-option advocacy doc ("we should rewrite in microservices") disguised as an analysis.
- Omitting the "do nothing / incremental improvement" baseline from comparison.
- Treating irreversible migrations or rewrites as casual two-way-door bets without staged off-ramps.
- Hiding ongoing operational burden, migration downtime, or team learning curves.
