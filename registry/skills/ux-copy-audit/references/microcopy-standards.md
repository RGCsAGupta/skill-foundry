# Microcopy Standards & Rewrite Patterns

Reference standards for clear, scannable product interface writing.

## 1. Core Microcopy Patterns

| Surface | Anti-Pattern | Standard Pattern |
| :--- | :--- | :--- |
| **Primary CTA** | `Submit`, `Save`, `OK` | `Create invoice`, `Save profile`, `Send 4 invites` |
| **Destructive Modal** | *"Are you sure?"* (`Cancel` / `OK`) | *"Delete 'Q4 Roadmap'?"* + consequence + (`Keep roadmap` / `Delete roadmap`) |
| **Inline Field Error** | *"Invalid input"* | *"Password must be at least 12 characters."* |
| **System / Network Error** | *"Error 503: Upstream timeout"* | *"Couldn't save your changes because the connection dropped. Your edits are still here—try saving again."* |
| **First-Run Empty State** | *"No items"* | *"[What belongs here] + [Value] + [Primary CTA]"* e.g. *"No alerts configured. Add a rule to get notified when latency spikes."* + `Create alert rule` |
| **Zero Search Results** | *"0 found"* | *"No invoices match 'acme' with status Paid. Try clearing filters or searching by invoice ID."* |

## 2. Three-Part Error Message Formula

1. **What failed:** *"Couldn't upload `report.pdf`."*
2. **Why (actionable):** *"The file is 28 MB, and the maximum size is 20 MB."*
3. **Next step:** *"Compress the PDF or split it into smaller files, then try again."*

*(Never expose stack traces, internal enum names, or raw HTTP codes to end users; if support needs a trace ID, place a small copyable reference ID below the plain-language message.)*

## 3. Terminology & Grammar Rules

- **Front-load keywords:** Put the distinguishing word first for fast scanning (`Export CSV` rather than `Click here to export CSV`).
- **Active voice & present tense:** `"Your changes are saved"` > `"Changes have been successfully saved by the system"`.
- **Sentence case:** Prefer sentence case for headings, labels, and buttons unless a brand style guide requires otherwise—it scans faster and reduces visual noise.
- **No double negatives:** Avoid `"Uncheck to disable notifications"` -> use `"Email notifications"` with On/Off or clear positive toggle label.
- **Slot-length check:** Buttons `1–3 words` (`<= 24 chars` ideal); inline errors `1 short sentence`; modal body `<= 2 short sentences`.

## 4. Destructive & Billing Confirmation Checklist

- State the exact **irreversible consequence** (e.g., *"Team members immediately lose access to 14 active integrations and billing resets to the Free tier limit."*).
- Name both actions symmetrically without trick framing: **`Keep Pro plan`** (safe default) and **`Downgrade to Free`** (destructive).
- Never put `"Cancel"` next to `"Cancel subscription"` (ambiguous pair); use **`Keep subscription`** vs. **`End subscription`**.

## 5. Before / After Audit Table Skeleton

| Surface / Slot | Current Copy | Defect | Recommended Copy |
| :--- | :--- | :--- | :--- |
| Primary modal button | `OK` | Generic verb | `Send invite` |
| API error banner | `Error 422: Invalid payload` | Raw code, no fix | `Card declined—check the expiry date or try another card.` |

