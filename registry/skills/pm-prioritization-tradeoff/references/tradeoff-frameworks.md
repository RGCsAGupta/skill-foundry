# Tradeoff & Scoring Guardrails

Reference guide for choosing sound prioritization frameworks and avoiding false quantitative precision.

## 1. Choosing the Right Lens

| Situation | Best Frame | Key Question |
| :--- | :--- | :--- |
| **Time-sensitive roadmap queue** | **CD3 (Cost of Delay / Duration)** | How much value per week do we lose by shipping B before A? |
| **Mixed product bets with unequal certainty** | **Evidence-Weighted Impact vs. Effort** | Which high-impact bet actually has evidence behind it vs. pure hope? |
| **Single-release scope cutting** | **Must / Should / Won't (Cut Line)** | What is the smallest coherent slice that delivers user value without breaking trust? |
| **Platform / tech-debt vs. features** | **Capacity Allocation + Bottleneck** | Does paying down debt X measurably unlock velocity or reliability for top roadmap goals? |

## 2. Anti-Theater Rules for RICE / Scoring Tables

If using numeric scores, enforce these rules so scoring clarifies judgment instead of masking bias:
1. **Anchor Confidence strictly to evidence:**
   - `100%` = Live experiment or production behavioral data.
   - `80%` = Repeated observed user behavior / prototype tests + sizing data.
   - `50%` = Indirect signals or customer requests without behavioral proof.
   - `<= 20%` = Internal intuition (must trigger discovery before full build).
2. **Include maintenance & support drag** in Effort, not just initial build weeks.
3. **Run a Flip Test:** Ask *"If Effort doubles or Impact halves on Item #1, does Item #2 win?"* If yes, highlight that sensitivity explicitly.

## 3. Opportunity-Cost Tradeoff Matrix Skeleton

| Candidate | Target Outcome Impact | Evidence Level | Est. Effort + Drag | Reversibility | Decision Bucket |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Option A** | [Expected effect] | [High/Med/Low + source] | [Size] | [High/Low] | **Do Now** |
| **Option B** | [Expected effect] | [High/Med/Low + source] | [Size] | [High/Low] | **Validate First** |
| **Option C** | [Expected effect] | [High/Med/Low + source] | [Size] | [High/Low] | **Defer (until X)** |

## 4. Hidden Costs Often Missed

- **Switching & cognitive load:** Adding another niche setting or workflow degrades core usability for everyone.
- **Irreversible commitments:** Public APIs, pricing promises, and data migrations carry permanent support cost.
- **Sequencing unlocks:** A smaller prerequisite may double the ROI of three downstream bets.
