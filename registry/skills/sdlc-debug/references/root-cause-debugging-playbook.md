# Root-Cause Debugging Playbook

Reference playbook for deterministic reproduction, hypothesis-driven isolation, blast-radius auditing, and permanent regression locking.

## 1. Reproduction-First Protocol

Before modifying any production code:
1. **Capture Exact Signals:** Full error message, stack trace, exit code, input payload, environment/version delta, and recent commits (`git log` / `git diff`).
2. **Minimize the Reproducer:** Write a failing unit/integration test or minimal CLI command that triggers the exact failure deterministically.
3. **Flaky / Timing Failures:** Isolate shared mutable state, clock/timezone assumptions, unseeded randomness, ordering dependencies, or race conditions; run repeatedly to confirm repro reliability.

## 2. Falsifiable Hypothesis Loop

| Step | Action | Anti-Pattern to Avoid |
| :--- | :--- | :--- |
| **1. Hypothesize** | Predict exact root mechanism (`X` happens because `Y` mutates `Z`) | Guessing blindly and tweaking lines until tests pass |
| **2. Probe** | Inspect state/logs/debugger at the boundary between expected and broken state | Adding defensive null checks without knowing why `null` arrived |
| **3. Verify** | Confirm probe matches prediction; if refuted, discard hypothesis and trace upstream | Patching a downstream symptom while leaving the upstream cause broken |

## 3. Blast-Radius & Regression Lock

- **Sibling Search:** `grep`/`rg` for identical patterns, duplicated helpers, or callers making the same flawed assumption across the codebase.
- **Clean Instrumentation:** Remove every temporary log, debug flag, or test override before finalizing.
- **Regression Proof:** Verify the new test **fails** before the fix (or against reverted behavior) and **passes** after the final edit alongside surrounding test, lint, and typecheck suites.

## 4. High-Leverage Diagnostics by Failure Class

| Failure Class | First Places to Inspect |
| :--- | :--- |
| **Regression after recent change** | `git log` / `git diff` on failing module, config defaults, or dependency bumps |
| **Flaky test / CI-only failure** | Shared global state, test execution order, clock/timezone assumptions, unawaited async work |
| **Production-only / env failure** | Missing env vars, file permissions, resource/timeout limits, data edge cases absent in fixtures |
| **Performance degradation** | N+1 queries, unbounded loops/allocations, missing indexes, synchronous blocking I/O |

## 5. Escalation Rule (Avoid Endless Patching)

If two independent hypotheses fail to resolve the root cause, pause edits, re-read the full execution path from entry point to failure, and re-verify environment assumptions rather than stacking speculative patches.

