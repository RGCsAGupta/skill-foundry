# Minto Pyramid & BLUF Editing Guide

Reference guide distilled from Barbara Minto (*The Pyramid Principle*) and BLUF executive communication standards.

## 1. The Pyramid Inversion Pattern

**Before (Chronological / Bottom-Up):**
> "Over the past two weeks we audited 4 vendors, reviewed pricing, talked to finance, and checked SOC2 reports. Vendor A costs $40k, Vendor B lacks SSO..." *(Reader waits until the end to learn what you want).*

**After (BLUF + Minto Pyramid):**
> **Recommendation:** Select Vendor C ($32k/yr) by Dec 10 to replace our legacy billing sync. It is the only option meeting SOC2 + SSO within budget.
> - **Security & Compliance:** Passes SOC2 Type II + SAML SSO (Vendor B lacks SSO).
> - **Total Cost:** $32k/yr—20% below budget and $8k cheaper than Vendor A.
> - **Migration Risk:** 2-week adapter swap with zero schema changes; rollback via feature flag.

## 2. MECE Grouping Check

Verify middle-layer pillars are:
- **Mutually Exclusive:** No point repeats under two headings.
- **Collectively Exhaustive:** No major dimension needed for the decision (cost, risk, timeline, customer impact) is missing.

## 3. Line-Editing Checklist

| Bloat Pattern | Fix |
| :--- | :--- |
| **Throat-clearing** (*"In today's fast-paced landscape, it is important to note..."*) | Delete completely; start with the concrete subject |
| **Buried ask** (*"Let me know your thoughts"*) | State exact decision, owner, and deadline (*"Approve option B by Thu 5pm"*) |
| **Nominalizations** (*"Make a decision regarding the implementation of..."*) | Use strong verbs (*"Decide whether to implement..."*) |
| **Empty superlatives** (*"Best-in-class, seamless, revolutionary"*) | Replace with concrete fact or flag as `[UNVERIFIED CLAIM]` |
| **Wall of text** | Use bold lead-ins, short paragraphs (<=3–4 lines), or compact tables |

## 4. Audience Calibration

- **Executives / Cross-Functional Leads:** BLUF decision/status, business impact, top 3 risks, specific ask. Appendix for deep data.
- **Practitioners / Engineers:** Constraints, edge cases, exact specs/tradeoffs, links to primary artifacts.
