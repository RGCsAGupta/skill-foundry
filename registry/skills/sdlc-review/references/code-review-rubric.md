# Code Review Rubric

Reference rubric for evidence-based code, diff, and design reviews focused on real defects rather than style noise.

## 1. Five-Tier Priority Audit Order

1. **Correctness & Invariants:** Logic bugs, off-by-one bounds, null/empty inputs, state transitions, race conditions, resource/handle leaks, partial failures.
2. **Contracts & Compatibility:** Breaking API/CLI/schema/config changes, missing migrations, unhandled error propagation, silently swallowed failures.
3. **Security & Data Integrity:** Missing AuthN/AuthZ checks, injection vectors (SQL/shell/XSS/path traversal), secret exposure, unsafe defaults, destructive edge cases.
4. **Test Quality:** Tests assert real behavior (not mocks of the unit under test), cover boundary/failure paths, and do not rely on fragile timing or relaxed assertions.
5. **Maintainability & Scope:** Unnecessary duplication, tangled responsibilities, dead code, or out-of-scope edits mixed into the diff.

## 2. Severity Classification

| Level | Meaning | Merge Action |
| :--- | :--- | :--- |
| **Blocker** | Correctness bug, data-loss/security flaw, broken contract, missing critical test | Must fix before merge |
| **Important** | Non-trivial edge case, brittle error handling, maintainability trap, weak coverage | Should fix or explicitly track |
| **Nit** | Optional naming/readability polish with no functional risk | Author discretion |

## 3. Evidence & Fresh-Context Protocol

- **Cite Verified Context Only:** Read full modified files and callers/callees before flagging an issue; include exact file path, line range, impact, and concrete fix direction.
- **Verdict + Gaps:** Always close with **`APPROVE`**, **`APPROVE WITH NOTES`**, or **`REQUEST CHANGES`**, plus explicit **`Verification Gaps`** (checks not run or environments unavailable).
- **Self-Review Check:** For high-stakes diffs you authored yourself, delegate to a read-only fresh-context reviewer subagent (when available) with neutral context so confirmation bias doesn't hide defects.

## 4. Compact Code Review Output Skeleton

```markdown
### Verdict: [APPROVE / APPROVE WITH NOTES / REQUEST CHANGES]
**Scope Reviewed:** [Branch/commit/files + verification commands observed]

#### Findings
- **[Blocker] `path/to/file.ext:L42-L55` — [Short Title]:** [Concrete bug/risk and impact]. *Fix:* [Specific direction].
- **[Important] `path/to/file.ext:L88` — [Short Title]:** [Edge case or maintainability issue]. *Fix:* [Specific direction].

#### Verification Gaps
- [Any paths, environments, or automated suites not executed]
```

