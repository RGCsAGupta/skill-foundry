# Example: AI-Assisted Workflow Decision Contract

Use this pattern when AI drafts summaries, classifications, or replies in high-consequence contexts:

1. **Expectation Notice (Initially):** Subtle header banner stating scope and verification duty: *"AI draft generated from selected source notes — verify facts and clinical/customer details before finalizing."*
2. **Grounded Workspace (During Interaction):**
   - Split or adjacent pane showing source snippets with clickable/linked evidence markers alongside each AI-drafted claim.
   - Qualitative confidence badge (`High confidence`, `Low confidence — verify`) paired with brief reason text rather than false-precision decimals.
3. **Human Agency & Fallback (When Wrong):**
   - Each AI suggestion supports `Accept`, `Edit inline`, and `Dismiss`.
   - Switching to **Manual mode** or simulating an AI outage keeps the user's current text intact and lets them complete the task manually without blocking.
   - Final submission requires an explicit primary review action (e.g., `Finalize & Save` or `Send Reply`)—never auto-commit on AI generation.
   - Lightweight feedback (`Helpful` / `Needs correction` + reason tags) logs without erasing work.
