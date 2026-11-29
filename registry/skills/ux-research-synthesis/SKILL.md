---
name: ux-research-synthesis
description: >-
  Synthesizes user interviews, usability test notes, and session observations
  into evidence-grounded insights using bottom-up affinity clustering, verbatim
  attribution, disconfirming evidence, and cognitive-bias checks. Use when
  analyzing qualitative UX research or usability testing. Do not use for desk
  or web research (research-synthesis) or sales/support ticket volume triage
  (gtm-feedback-triage).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [design, ux-research, synthesis, affinity-mapping, cognitive-bias, interviews]
---

# UX Research Synthesis SOP

Turn raw qualitative sessions into trustworthy, bias-checked user insights—never cherry-picked quotes confirming a pre-existing idea.

## Preconditions

- Raw user interview notes, transcripts, usability observations, or session logs are provided.
- Research question or target decision is stated (or summarized from the notes).

## Workflow

1. **Inventory participant sample and research context**
   - Record sample size, user segments/roles, task context, and any methodology caveats (e.g., leading prompts, unrepresentative power users).
   - Never fabricate quotes, participant IDs, or sample counts not present in source material.

2. **Cluster observations bottom-up before labeling conclusions**
   - Extract atomic behavioral observations (*what users did or struggled with*), keeping behavior distinct from user opinions/feature wishes.
   - Group related observations into themes with participant counts (`n/N`) and verbatim supporting quotes.

3. **Translate themes into structured "So What?" insights**
   - Frame each core insight as: *"[User segment] tries to [goal], encounters [specific friction], because [underlying mental model or workflow mismatch]."*
   - Distinguish **frequency** (how many hit it) from **severity** (task blocker vs. minor annoyance).

4. **Actively surface disconfirming evidence and run the 5-bias check**
   - Document counter-examples, participants who succeeded differently, or conflicting workflows.
   - Audit synthesis for Confirmation Bias, Recency Bias, Leading-Question contamination, False Consensus, and Availability Heuristic.

5. **Map prioritized recommendations with confidence levels**
   - Connect top insights to concrete design/product actions (Quick Wins vs. Deeper Discovery) and note what remains untested.

## Load On Demand

Read [Bias & Synthesis Reference](./references/bias-and-synthesis-guide.md) when coding messy transcripts, auditing interview quality, or separating behavior from self-reported wishes.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Every theme cites exact participant counts (`n/N`) and verbatim evidence from provided notes.
- [ ] Behavioral observations are separated from speculative user feature requests.
- [ ] Disconfirming evidence and sample/methodology limitations are explicitly documented.
- [ ] All 5 cognitive biases are checked and flagged if present in the source data or synthesis.

## Failure Modes to Avoid

- Cherry-picking 1–2 dramatic quotes that support what the team already wanted to build.
- Treating "users said they want feature X" as proof without uncovering the underlying workflow friction.
- Overgeneralizing from 2–3 unrepresentative participants without stating sample limits.
- Inventing or paraphrasing quotes in quotation marks as if they were verbatim.
