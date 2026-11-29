# Decision Memo Template & Door Rubric

Reference guide combining Amazon Narrative Memo / RFC structure and Two-Way vs. One-Way Door governance.

## 1. Reversibility Classification

| Class | Meaning | Required Rigor |
| :--- | :--- | :--- |
| **Two-Way Door (Reversible)** | Easily undone at low cost within days/weeks (feature flag, internal tool trial, reversible workflow) | Fast 1-page memo; bias toward action + monitor |
| **One-Way Door (High Lock-In / Irreversible)** | Very costly or slow to undo (public API, core schema, full rewrite, multi-year vendor, org split) | Deep alternatives comparison, staged pilot/strangler path, explicit dissent audit, formal sign-off |

## 2. Narrative Decision Memo Skeleton

```markdown
# Decision: [Exact Question to Decide]
**Decision Owner (DRI):** [Name] | **Approvers:** [Names] | **Decide By:** [Date]
**Reversibility:** One-Way Door / Two-Way Door

## 1. BLUF Recommendation
[2-3 sentences: chosen option, primary reason tied to tenets, key tradeoff accepted.]

## 2. Context & Guiding Tenets
- **Problem / Trigger:** [Why decide now, supported by observed facts/metrics]
- **Tenets (Ranked):** 1. [e.g., Zero downtime]  2. [e.g., Ship within Q2]  3. [e.g., Keep fixed cost <$X]

## 3. Options Considered
| Criterion | Option 1: Status Quo / Incremental | Option 2: Staged / Hybrid | Option 3: Full Rewrite / New Vendor |
| :--- | :--- | :--- | :--- |
| **Upfront Cost & Time** | ... | ... | ... |
| **Ongoing Ops Burden** | ... | ... | ... |
| **Key Upside** | ... | ... | ... |
| **Key Risk & Lock-in** | ... | ... | ... |

## 4. Hard Tradeoffs & FAQ (Steelman Objections)
- **Q: Why not [rejected popular option]?** A: [...]
- **Q: What happens if [key assumption] fails?** A: [Mitigation / off-ramp]

## 5. Next Steps & Review Trigger
- [Owner] executes [Phase 1 milestone] by [Date]; revisit if [tripwire metric] occurs.
```

## 3. Anti-Rewrite / Anti-Hype Guardrail

Whenever a proposal recommends a full rewrite, new platform, or major trend adoption ("because big tech does it"), require proving:
1. Why the incremental/modular fix on the existing system fails to resolve the measured bottleneck.
2. How existing customer traffic/data migrates safely without halting product delivery.
