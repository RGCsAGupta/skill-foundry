# VoC Triage Framework

Reference framework for converting raw sales, support, and churn feedback into high-signal routing decisions.

## 1. Request-to-Problem Translation

| Raw Customer Ask | Underlying Problem | True Fix Type |
| :--- | :--- | :--- |
| *"We need an Excel export button"* | Weekly finance reconciliation requires VLOOKUP against ERP | Product / API or Integration |
| *"Why can't I invite contractors?"* | Role permissions exist, but buried under Billing instead of Team | **UX / Enablement (already built!)** |
| *"Your tool is missing enterprise SSO"* | Security checklist blocks >100-seat deals during procurement | Hard ICP Blocker (Product) |

## 2. Signal Weighting Rubric

- **Tier 1 (Immediate Escalation):** Causes churn, failed onboarding, or blocked deals across multiple **best-fit ICP** accounts.
- **Tier 2 (High Signal):** Repeated friction across target segment creating heavy manual workarounds or support load.
- **Tier 3 (Watchlist):** Single-account customization, non-ICP request, or nice-to-have polish.

## 3. Separating Vocal Outliers from Broad ICP Pain

Before escalating any theme, run three sanity checks:
1. **Account Concentration:** Did 12 mentions come from 12 distinct ICP accounts, or 12 tickets from 1 noisy non-ICP user?
2. **Segment Alignment:** Does building this serve our core target segment, or pull the product toward an unsupported edge vertical?
3. **Already-Solved Check:** Did the customer fail because the capability is missing, or because onboarding/UI/sales explanation hid an existing feature?

## 4. Compact VoC Triage Digest Skeleton

1. **Sample & Bias Note:** Total items analyzed, channels (sales/support/churn), missing segment/ARR data flagged.
2. **Top Problem Themes (Ranked):** Theme, count/segments, verbatim quote, underlying workflow pain, counter-signals.
3. **Action Routing Table:**
   - **Build / Discover:** `[Theme -> pm-problem-discovery]`
   - **Fix Bug / UX:** `[Theme -> sdlc-debug / ux-flow-audit]`
   - **Enablement / Docs / GTM:** `[Misunderstood capability -> docs/sales FAQ]`
   - **Decline / Park:** `[Non-ICP or conflicting ask + rationale]`

