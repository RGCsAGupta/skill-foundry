# State Completeness Matrix

Reference checklist to catch non-happy-path gaps in user journeys before design handoff or engineering build.

## 1. The 9 Required States per Screen / Step

| State | Failure If Missing | Required Design Specification |
| :--- | :--- | :--- |
| **1. First-Run / Empty** | Blank canvas looks broken | Explain purpose, show example or starter template, provide 1 clear primary CTA |
| **2. Filtered / Zero Search** | Looks like all user data disappeared | State `"No matches for [query]"`, keep filters editable, provide 1-click `Reset filters` |
| **3. Loading / Slow (>1s)** | Double-clicks, duplicate submits, perceived freeze | Immediate pending indicator, disable duplicate submit cleanly, non-blocking skeleton/progress |
| **4. Partial / Overflow** | Broken layout or invisible truncation | Graceful wrapping/truncation with full access, pagination/virtualization, clear total counts |
| **5. Offline / Timeout** | Lost work or cryptic spinner forever | Honest failure notice, retry action preserving user edits, offline indicator if applicable |
| **6. Validation & Error Recovery** | Wiped form fields or vague "Invalid input" | Validate on blur/submit, inline field-level fix guidance, **never wipe user input** |
| **7. Permissions / Entitlements** | Crash, 403 dead-end, or hidden mystery controls | Clear explanation of why restricted + exact path to request access, upgrade, or switch role |
| **8. Interruption / Re-entry** | User loses 10 minutes of work on tab close | Auto-save drafts or warn on unsaved navigation; resume at exact step after auth/redirect |
| **9. Destructive / Irreversible** | Accidental permanent deletion | Reversible actions get instant action + **Undo**; irreversible deletes/charges get explicit impact preview + typed/deliberate confirm |

## 2. Journey Continuity Checks

- **Entry Orientation:** Can a first-time user tell what happens here and what prerequisites are needed before starting?
- **Context Preservation:** When opening a detail view from a filtered list, does returning preserve scroll position and filters?
- **Async / Background Handoff:** For actions taking `> 5s` (imports, exports, billing webhooks), what happens if the user leaves the page?
- **Terminal Next Step:** After success confirmation, is there a direct link to use what was just created/updated?

## 3. Role, Billing & Multi-Tab Edge Cases

- **Role / Permission Change Mid-Session:** If an admin revokes access or a trial expires while a user is mid-form, show a clear recoverable state rather than a silent 403 error that discards edits.
- **Concurrent / Duplicate Submissions:** Disable primary action with a loading label (`Saving...`) and use idempotent request handling so double-clicks cannot create duplicate records or double charges.
- **Browser Back / Forward & Deep Links:** Direct URLs to sub-steps (e.g., `/settings/billing/confirm`) must either hydrate gracefully or redirect cleanly to the safe entry point.

## 4. Compact Flow-Audit Report Format

1. **Journey Summary & Assumptions:** Scope audited + missing context flagged.
2. **State Coverage Matrix:** Screen/step × 9 states (`Covered` / `Missing` / `Partial`).
3. **Blocking Gaps (Fix Before Build):** Exact failure scenario + required recovery UX.
4. **Friction & Recovery Enhancements:** High-leverage polish.
5. **Microcopy & Confirmation Fixes:** Vague CTAs or unguarded destructive actions.

