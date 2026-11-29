# Human-AI Interaction Guidelines

*Sources: Amershi et al. (CHI 2019, Guidelines G1–G18); Google People + AI (PAIR) Guidebook.*

Probabilistic AI features introduce uncertainty, hallucination risk, and trust miscalibration. Apply these four lifecycle rules whenever designing AI-assisted workflows:

## 1. Initially — Set Accurate Expectations (G1, G2, PAIR Mental Models)
- **State capabilities & boundaries concisely:** Tell the user what the AI draft/classification can do and where human verification is required (e.g., "Drafts summary from selected note — verify clinical/customer facts before sending").
- **Do not anthropomorphize or claim certainty:** Frame outputs as draft suggestions or decision support, not authoritative facts.

## 2. During Interaction — Grounding & Calibrated Confidence (G3–G6, PAIR Explainability)
- **Show grounding sources:** Link or highlight the exact source snippet, timestamp, or record supporting each AI claim so users can verify in one glance without hunting.
- **Qualitative confidence over false precision:** Prefer clear confidence tiers (`High confidence`, `Low confidence — verify`, `Needs review`) with brief rationale over opaque raw percentages (`87.34%`).
- **Context-sensitive timing:** Do not interrupt active typing with unsolicited popups; anchor suggestions adjacent to the workspace.

## 3. When Wrong — Agency, Editing, Approval Gates & Fallback (G7–G11, PAIR Graceful Failure)
- **Never auto-commit consequential outputs:** Sending customer emails, finalizing clinical triage, or mutating records from AI output must pass through an explicit human review/send button.
- **1-click Dismiss, Accept, and Inline Edit:** Users must be able to edit AI text directly in place, dismiss/reject an unhelpful suggestion (`Escape` or `Dismiss`), or accept individual items selectively.
- **Graceful Manual Fallback:** Always provide a clean, working manual mode (e.g., "Switch to manual entry" or simulated AI failure recovery that preserves the user's draft and lets them finish manually).

## 4. Over Time — Granular Feedback & Control (G12–G18)
- **Granular feedback with clear impact:** Offer lightweight feedback (`Helpful` / `Needs edit` + optional reason tags like `Inaccurate` / `Wrong tone`) and briefly state what the feedback affects without clearing current work.
- **Global controls:** Allow users to turn auto-suggestions on/off or regenerate without losing manual edits.
