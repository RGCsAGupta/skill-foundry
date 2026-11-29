# Discovery Frameworks & Risk Rubric

Reference guide distilled from Marty Cagan (Four Big Risks) and Teresa Torres (Opportunity Solution Trees & Assumption Testing).

## 1. Opportunity Solution Tree (OST) Skeleton

```text
Desired Outcome (measurable customer/business behavior)
├── Opportunity A (specific user pain, need, or desire + evidence)
│   ├── Solution A1 ──► Riskiest Assumptions (Desirability / Usability / Feasibility / Viability)
│   └── Solution A2 ──► Riskiest Assumptions
└── Opportunity B (alternative friction point)
```

Keep opportunities grounded in observed user reality (workflow bottlenecks, workarounds, drop-offs), never disguised feature wishes ("Users need a Slack integration").

## 2. Marty Cagan's Four Big Risks Audit

| Risk | Core Question | Typical Blind Spots |
| :--- | :--- | :--- |
| **Value** | Will users choose and keep using this? | Solving an infrequent annoyance; switching cost exceeds benefit |
| **Usability** | Can users complete the task without help? | Hidden prerequisites; jargon; unintuitive multi-step flows |
| **Feasibility** | Can engineering build & scale it reliably? | Data availability, latency/cost ceilings, third-party API limits |
| **Viability** | Does it work for the business? | Margin erosion, legal/compliance/PII risk, sales/support burden |

## 3. Assumption Mapping (Impact x Uncertainty)

Rate every critical assumption on two axes:
- **Importance (High/Low):** If this assumption is false, does the initiative fail?
- **Evidence (Strong/Weak):** Do we have observed behavioral data proving it, or only opinion?

Focus discovery strictly on **High Importance + Weak Evidence** assumptions.

## 4. Riskiest Assumption Test (RAT) Patterns

| Assumption Type | Fast Validation Method (< 1 week) | Falsification Signal |
| :--- | :--- | :--- |
| **Demand / Value** | Concierge/manual service, clickable prototype, demand door, customer pre-commitment | Users abandon before value moment or decline manual workaround |
| **Usability** | Unmoderated/moderated 5-user task test with realistic sample data | Users stall >60s, misinterpret controls, or fail core task |
| **Feasibility** | Time-boxed technical spike on real production-scale sample | Exceeds latency/cost budget or lacks required source data |
| **Viability** | Legal/security/unit-economics pre-check with actual constraints | Unit cost exceeds willingness to pay or violates policy |

## 5. Evidence Quality Ladder (Weakest to Strongest)

1. Internal team intuition (weakest — treat as assumption).
2. Prospective hypotheticals ("Would you use X?").
3. Historical interviews recounting specific past behavior ("Walk me through the last time you...").
4. Observed behavior in prototypes, support logs, or production telemetry (strongest).

## 6. Compact Discovery Output Skeleton

1. **Outcome & Segment:** Who + measurable behavior change.
2. **Problem Evidence vs. Open Gaps:** What is proven vs. unknown.
3. **Top Opportunities & Candidate Solutions (2–3):** Including a minimal/non-code option.
4. **4-Risk Summary & Riskiest Assumptions:** Ranked table.
5. **Validation Plan:** Specific RATs + exact Go / Pivot / Stop criteria.
