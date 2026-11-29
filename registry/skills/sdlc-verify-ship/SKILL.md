---
name: sdlc-verify-ship
description: >-
  Universal SOP for final verification and ship readiness before declaring work
  complete, opening a PR, merging, or releasing. Use at the end of any
  engineering task once edits are finished. Do not use while actively exploring
  or mid-implementation.
license: MIT
metadata:
  author: universal-sops
  version: "1.1.0"
  tags: [engineering, verification, release, ship-readiness, qa, sdlc]
---

# Final Verification & Ship-Readiness SOP

Prove with fresh, post-edit evidence that the change is complete, clean, safe to ship, and accurately reported.

## Preconditions

- Implementation, bug fix, or refactoring edits are believed complete.

## Workflow

1. **Inspect full working tree and diff**
   - Check `git status` / `git diff` (or modified files) for untracked scratch files, leftover debug statements, unintended edits, lockfile/dependency churn, or accidental credentials/secrets.

2. **Run fresh verification after the final edit**
   - Execute the repository's full relevant verification suite *after* the last edit: build/compile, formatter/linter, typechecker, and automated tests.
   - Never rely on earlier pre-edit runs or memory; if a check is skipped, filtered, or mocked, record the exact scope.

3. **Check operational & compatibility readiness**
   - Confirm schema/data migrations, config/env variable additions, feature flags, backward compatibility, and rollback steps are documented and safe.
   - Verify user/developer documentation or changelogs match the implemented behavior if public behavior changed.

4. **Reconcile every acceptance criterion**
   - Map each original requirement or acceptance criterion to concrete observed evidence (file/symbol + command output).
   - Explicitly list any **`Verification Gaps`** (environments not available, manual QA needed, skipped tests) and **`Remaining Risks`**.

5. **Escalate high-stakes work to independent review**
   - For security-sensitive, data-mutating, cross-cutting, or complex changes, run `sdlc-review` (ideally via a fresh-context reviewer subagent if available) before final sign-off.

6. **Deliver an evidence-backed completion report**
   - Summarize: (a) what changed (with exact file links), (b) exact commands run and raw pass/fail counts/outcomes, (c) remaining risks or verification gaps, and (d) any decisions or actions needed from the user.

## Load On Demand

Read [Ship-Readiness Checklist](./references/ship-readiness-checklist.md) when auditing working trees for leaks/stray files, verifying operational/rollback readiness, or writing final verification reports.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Working tree is clean of stray artifacts, debug code, and unintended changes.
- [ ] All applicable build, lint, typecheck, and test commands ran *after the final edit* and passed (or exact failures/skips are disclosed).
- [ ] Operational impact (migrations, config, compatibility, rollback) is accounted for.
- [ ] Every claim in the final report matches directly observed files and command outputs.

## Failure Modes to Avoid

- Declaring "all tests pass" after running only a subset or running tests before the final edit.
- Ignoring untracked files, temporary scripts, or accidental dependency/config changes in the working tree.
- Hiding unverified assumptions, flaky reruns, or missing environment checks instead of reporting them as gaps.
