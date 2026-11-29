---
name: sdlc-debug
description: >-
  Universal SOP for root-cause debugging and regression locking. Use when
  investigating or fixing bugs, test failures, regressions, crashes, flaky
  behavior, or performance defects in any stack. Do not use for new features
  (use sdlc-implement) or pure cleanup (use sdlc-refactor).
license: MIT
metadata:
  author: universal-sops
  version: "1.1.0"
  tags: [engineering, debugging, root-cause, regression-test, triage, sdlc]
---

# Root-Cause Debugging SOP

Reproduce reliably, prove the root cause with evidence, apply the minimal sound fix, and lock it with a regression test.

## Preconditions

- Observed failure symptom, error output, failing test, or unexpected behavior report.

## Workflow

1. **Capture exact failure signals**
   - Record exact error messages, stack traces, exit codes, failing inputs, environment/config details, and recent changes (`git log` / `git diff` if applicable).

2. **Reproduce deterministically before editing**
   - Create or run the smallest command or failing test that reproduces the bug reliably.
   - If the bug cannot be reproduced yet, gather missing diagnostics or narrow the environment delta before changing production logic.

3. **Isolate root cause with falsifiable hypotheses**
   - Trace execution from symptom back to origin using code inspection, targeted logs, or debugger/test probes.
   - Form explicit hypotheses and test them; do not guess-and-patch symptoms (e.g., adding defensive `null` checks without knowing why a value is `null`).

4. **Assess blast radius**
   - Search for sibling call sites, duplicated logic, or shared helpers that exhibit the same faulty assumption.

5. **Apply a minimal, sound fix and clean instrumentation**
   - Fix the underlying cause cleanly without introducing unrelated changes.
   - Remove all temporary debug logging, probes, or diagnostic edits.

6. **Lock with a permanent regression test**
   - Add or update an automated test that fails without the fix and passes with it. (If automated testing is impossible in the environment, document why and provide exact manual reproduction verification.)

7. **Verify across surrounding checks**
   - Run the new regression test, related test suites, linter, and typechecker/build after the final edit.

## Load On Demand

Read [Root-Cause Debugging Playbook](./references/root-cause-debugging-playbook.md) when isolating flaky/concurrency bugs, running falsifiable hypothesis loops, or checking sibling blast radius.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Root cause is identified and supported by direct code or runtime evidence.
- [ ] Reproduction case failed before the fix and passes after the final edit.
- [ ] Permanent regression test is in place (or an explicit verification gap is documented).
- [ ] No temporary debug code remains, and surrounding tests/checks pass.

## Failure Modes to Avoid

- Applying shotgun edits or symptomatic workarounds without understanding why the failure happened.
- Fixing only one call site while leaving identical buggy sibling paths broken.
- Leaving temporary debug prints, bypassed guards, or weakened assertions in the codebase.
- Claiming a bug is fixed based on code reading alone without running the reproduction after the final edit.
