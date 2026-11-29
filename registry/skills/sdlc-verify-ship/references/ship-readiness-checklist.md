# Ship-Readiness Checklist

Reference gate for final working-tree hygiene, post-edit verification, operational safety, and honest completion reporting.

## 1. Working-Tree & Diff Audit

Before running final checks or opening a PR, inspect `git status` and `git diff`:
- [ ] Zero untracked scratch scripts, temporary outputs, or leftover debug prints (`print`, `console.log`, `dbg!`).
- [ ] Zero accidental edits to unrelated files, lockfiles, or shared test harnesses.
- [ ] Zero hardcoded credentials, API keys, tokens, or local machine paths (`/home/user/...` or OS user-home paths).

## 2. Fresh Post-Edit Verification Rules

| Rule | Standard |
| :--- | :--- |
| **Run after final edit** | Pre-edit or stale test results do not count; re-run build, lint, typecheck, and tests after the last code edit |
| **Exact scope disclosure** | If a suite was filtered, mocked, or skipped due to missing environment/credentials, state the exact scope explicitly |
| **Zero silent relaxation** | Never report a run with skipped/weakened tests as a full unconditional pass |

## 3. Operational & Compatibility Checks

- **Migrations & Rollback:** Database/config/state migrations are backward-compatible and have a documented revert/rollback path.
- **Environment & Docs:** New flags, env vars, CLI options, or public API changes are reflected in README/docs/changelogs.
- **High-Stakes Sign-Off:** Security, auth, billing, or data-mutating changes underwent an independent `sdlc-review` pass.

## 4. Honest Completion Report Template

1. **Changes Made:** Concise summary with verified file links.
2. **Checks Run & Raw Outcomes:** Exact commands executed post-edit and observed pass/fail counts.
3. **Verification Gaps & Remaining Risks:** Anything not tested in live/prod conditions.
4. **Decisions / Next Actions Needed:** Any user approvals or follow-up steps required.

## 5. High-Stakes Pre-Ship Triggers

Require an extra `sdlc-review` pass before shipping whenever the change touches:
- Authentication, authorization, permissions, cryptography, or secret handling.
- Billing, payments, destructive deletes, or irreversible data migrations.
- Public API/CLI contracts, shared infrastructure hooks, or cross-service schemas.

