---
name: ux-copy-audit
description: >-
  Audits and rewrites UI microcopy including button labels, navigation, empty
  states, onboarding prompts, destructive confirmations, and error messages for
  clarity and actionability. Use when reviewing or writing product interface
  text. Do not use for marketing positioning or landing-page messaging
  (gtm-positioning-brief) or long-form document editing (writing-clarity-edit).
license: MIT
metadata:
  author: universal-sops
  version: "1.0.0"
  tags: [design, ux-writing, microcopy, error-messages, cta, clarity]
---

# UI Microcopy Audit SOP

Make every label, empty state, confirmation, and error message immediately scannable, consistent, and actionable.

## Preconditions

- Interface copy, error strings, empty states, CTAs, or screen text to audit/improve.
- Intended user action and system behavior are clear (or gaps are flagged).

## Workflow

1. **Audit terminology consistency and user vocabulary**
   - Verify one concept uses one consistent term across navigation, headings, buttons, and emails (no mixing "Workspace / Org / Team" for the same object).
   - Replace internal engineering/system jargon ("422 Unprocessable Entity", "Payload token expired") with plain user language.

2. **Enforce front-loaded, specific action labels**
   - Replace vague verbs (`Submit`, `OK`, `Yes`, `Continue`, `Click here`) with specific verb + object (`Save changes`, `Send invite`, `Delete project`, `Keep editing`).
   - Ensure destructive confirmation buttons name the exact destructive consequence (`Delete 3 files`, never `OK`).

3. **Fix error messages using the 3-part rule**
   - Every error must state: (1) **what happened**, (2) **why** (in user terms), and (3) **exactly how to fix or recover**—without blaming the user.

4. **Upgrade empty states and helper copy**
   - Ensure empty states explain *why it's empty* and *what action populates it*.
   - Keep instructions scannable at the point of need; move long explanations out of dense inline paragraphs.

5. **Deliver before/after rewrites with rationale**
   - Present a crisp table of original copy, defect, and recommended replacement (with character-space awareness for tight UI slots).

## Load On Demand

Read [Microcopy Standards & Rewrite Patterns](./references/microcopy-standards.md) when rewriting error catalogs, destructive dialogs, empty states, or onboarding tooltips.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] No generic CTAs (`OK`, `Submit`, `Yes/No`) remain on consequential or ambiguous actions.
- [ ] Every error message states what happened, why, and the concrete recovery step.
- [ ] Object terminology is consistent across all audited strings with zero raw system codes/jargon.
- [ ] Rewrites fit realistic UI slot lengths (buttons, headers, inline errors).

## Failure Modes to Avoid

- Writing clever, cute, or apologetic error copy that hides what the user must actually do next.
- Using negative or double-negative button pairs ("Cancel canceling subscription?" -> Yes / No).
- Blaming the user ("You entered an invalid email") instead of neutral, helpful guidance ("Enter an email like name@company.com").
- Expanding tight 2-word button slots into 8-word sentences that break layout.
