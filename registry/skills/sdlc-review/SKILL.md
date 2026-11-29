---
name: sdlc-review
description: >-
  Universal SOP for thorough code, diff, and design review. Use when reviewing
  a pull request, branch diff, commit range, technical spec, or completed
  implementation for defects, security risks, and maintainability. Do not use as
  a substitute for running automated builds and tests.
license: MIT
metadata:
  author: universal-sops
  version: "1.1.0"
  tags: [engineering, code-review, pr-review, security-review, quality, sdlc]
---

# Code & Deliverable Review SOP

Conduct an evidence-based review focused on real defects, edge cases, security, and verification quality—not style nitpicks.

## Preconditions

- A defined review target exists (diff, branch, commit range, files, or design doc) and its intended goal is known.

## Workflow

1. **Understand intent and read full surrounding context**
   - Clarify what the change is supposed to achieve.
   - Read the complete modified files and key callers/callees—not just isolated diff hunks—to catch broken invariants and missed call sites.

2. **Audit in priority order**
   - **Correctness & invariants:** Logic errors, off-by-one bugs, state transitions, concurrency/race conditions, null/empty handling, resource leaks.
   - **Contracts & compatibility:** Breaking API/schema/config changes, missing migrations, unhandled error paths.
   - **Security & data integrity:** AuthN/AuthZ checks, input validation, injection risks, secret exposure, unsafe defaults, destructive edge cases.
   - **Test quality:** Tests actually exercise the new/changed behavior, test failure/boundary cases, and avoid brittle or tautological mocks.
   - **Maintainability & scope:** Unnecessary complexity, duplicated logic, dead code, or unrelated changes.

3. **Verify every claim against primary sources**
   - Confirm symbol names, types, APIs, and control flow in the actual files before reporting an issue. Never speculate about unseen code as fact.

4. **Classify findings by severity with actionable guidance**
   - **`Blocker`:** Must fix before merge/ship (bugs, data loss, security flaw, broken contract, missing critical test).
   - **`Important`:** Should fix (non-trivial edge case, maintainability trap, brittle error handling, weak test coverage).
   - **`Nit`:** Optional polish (minor naming/clarity suggestion).
   - Include exact file path, line numbers, why it matters, and a concrete fix direction for each finding.

5. **Deliver a clear verdict and verification gaps**
   - State **`APPROVE`**, **`APPROVE WITH NOTES`**, or **`REQUEST CHANGES`**.
   - List any **`Verification Gaps`** (e.g., tests not run, runtime environment unavailable, untested paths).
   - *Tip:* When reviewing your own high-stakes changes and a fresh-context read-only reviewer subagent is available, delegate verification to it with neutral context (objective, criteria, changed files, raw check outputs).

## Load On Demand

Read [Code Review Rubric](./references/code-review-rubric.md) when prioritizing security/correctness audits, assigning `Blocker`/`Important`/`Nit` levels, or packaging context for a fresh-context reviewer.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Full changed files and affected callers were inspected, not only diff snippets.
- [ ] Every reported finding cites verified file/line locations and explains concrete impact.
- [ ] Severity classification, verdict, and verification gaps are explicitly stated.

## Failure Modes to Avoid

- Rubber-stamping changes based on a quick glance or trusting that tests pass without checking assertions.
- Flooding reviews with formatting/style preferences while missing logic, concurrency, or security bugs.
- Reporting speculative bugs without verifying how callers or libraries actually behave.
