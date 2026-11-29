# Bias & Synthesis Reference

Distilled qualitative UX synthesis standards and bias defenses.

## 1. Observation vs. Interpretation vs. Request

| Raw Signal Type | Example | How to Use |
| :--- | :--- | :--- |
| **Observed Behavior (Strongest)** | "4/6 paused >20s on Billing, clicked Profile instead" | Primary proof of usability/IA breakdown |
| **Past Behavioral Recall** | "Last Friday I exported to CSV to compare 3 accounts" | Strong proof of current workaround & job-to-be-done |
| **Prospective Wish / Opinion (Weakest)** | "I would totally use an AI assistant here" | Do NOT treat as demand proof; probe underlying friction |

## 2. Five-Bias Audit Checklist

| Bias | Symptom in Synthesis | Required Guardrail |
| :--- | :--- | :--- |
| **Confirmation Bias** | Only quoting sessions that validate the team's mockup | Add a mandatory **"Disconfirming / Edge Cases"** subsection per major theme |
| **Recency Bias** | Overweighting the final 1–2 interviews | Tabulate participant IDs across *all* sessions before ranking themes |
| **Leading-Question Contamination** | Citing answers to *"Don't you think X is easier?"* as insight | Downgrade confidence on answers prompted by leading questions |
| **False Consensus Effect** | Assuming internal team mental models match users | Cite user terminology verbatim rather than team jargon |
| **Availability Heuristic** | One vivid angry rant overrides quiet majority success | Report exact `n/N` ratio and task completion rate alongside severity |

## 3. Severity vs. Frequency Matrix

- **Critical (Fix Immediately):** Blocks core task completion or risks data/money loss, even if `n` is moderate.
- **High:** Frequent friction (`>= 40%` of relevant participants) causing workarounds or abandonment.
- **Moderate:** Recoverable confusion or slowness with clear workaround.
- **Low:** Minor preference or isolated edge case; monitor before redesigning.

## 4. Compact Synthesis Output Skeleton

1. **Sample & Method Caveats:** `N` participants, segments, tasks, and bias flags.
2. **Top Insights (Ranked by Severity x Frequency):** Each with `[n/N]`, verbatim quote(s), *Why it happens*, and *Counter-evidence*.
3. **Behavioral Workarounds Observed:** Existing hacks users rely on.
4. **Open Questions & Recommended Next Tests:** What qualitative data could *not* answer.
