# Forms, Onboarding & Validation

*Sources: Baymard Institute; Nielsen Norman Group (Form Usability, Error Messages); USWDS (Complex Forms); W3C WCAG 2.2 (3.3.7 Redundant Entry, 3.3.8 Accessible Authentication).*

## 1. Layout & Labeling
1. **Single-Column Vertical Flow:** Stack fields vertically. Only place short, semantically bound fields side-by-side (e.g., `City / State / ZIP`).
2. **Permanent External Labels:** Place `<label for="id">` visibly above every input. Never use `placeholder` as the sole label (it vanishes on focus and strains working memory). Use placeholders strictly for format examples (`e.g., 12-3456789`).
3. **Grouping & Required Markers:** Group related radio buttons or checkboxes inside `<fieldset><legend>...</legend></fieldset>`. Mark optional fields (`(optional)`) when most fields are required, or required fields explicitly when few are required.
4. **Touch & Spacing (Gestalt Proximity):** Gap between label and its input should be `4–8px`; gap between distinct form groups `20–28px`. Size inputs/buttons `≥44px` tall for touch ergonomics.

## 2. Validation Timing & Error Recovery
1. **Validate `onBlur` and on Submit:** Never display an error while the user is still typing the first characters of a field. Validate once focus leaves the field (`blur`) or on step submission.
2. **Dynamic Clearing:** As soon as the user fixes a flagged field (`input` event when previously invalid), clear the error state immediately.
3. **Constructive Inline Errors:** Link error text via `aria-describedby` directly below the input, paired with `aria-invalid="true"`. State *what* is wrong and *how* to fix it in neutral, non-blaming language ("Enter a 9-digit EIN such as 12-3456789", not "Invalid input").
4. **Multi-Field Error Summary:** On failed submit, show a concise summary (`role="alert"` or `tabindex="-1"` focused summary) listing jump links to errors, and focus the first invalid input.
5. **Never Wipe User Input:** Preserve every entered value across validation errors, network/submission failures, and Back/Next navigation.

## 3. Onboarding & Multi-Step Flows
1. **Visible Progress & Low-Memory Summary:** Show current step (`Step 2 of 3: Payout Method`), let users navigate back without losing entries, and summarize prior choices on the final review step with inline `Edit` links back to each section.
2. **No Redundant Entry (WCAG 3.3.7):** Pre-fill or offer a single checkbox to reuse earlier entries (e.g., legal name or address).
3. **Accessible Authentication (WCAG 3.3.8):** Never block `paste` (`onpaste="return false"`) on email, password, verification code, or account-number fields. Support password managers and avoid cognitive puzzle gates.
