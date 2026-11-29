---
name: sdlc-implement
description: >-
  Universal SOP for implementing features and behavioral changes cleanly in any
  stack. Use when building new features, endpoints, modules, UI flows, or
  planned modifications. Do not use for pure bug diagnosis (use sdlc-debug) or
  behavior-preserving restructuring (use sdlc-refactor).
license: MIT
metadata:
  author: universal-sops
  version: "1.1.0"
  tags: [engineering, implementation, testing, vertical-slice, tdd, code-quality, sdlc]
---

# Feature Implementation SOP

Deliver scoped, idiomatic, tested code that fits the repository's existing architecture and toolchain.

## Preconditions

- Requirements and acceptance criteria are clear (run `sdlc-spec-design` first if non-trivial or ambiguous).
- Target workspace is readable and writable.

## Workflow

1. **Discover local conventions and toolchain**
   - Inspect project manifests, build configs, and sibling files to identify language idioms, directory layout, formatting, linting, typechecking, and test commands.
   - Match the repository's existing patterns, naming, and error-handling style rather than inventing a parallel style.

2. **Check baseline health before editing**
   - Run the relevant existing tests or build command (when fast/feasible) so pre-existing failures are distinguished from regressions you introduce.

3. **Build in minimal vertical slices**
   - Implement end-to-end slices that can be compiled and verified incrementally rather than making sweeping, untested edits across many files.
   - Keep diffs strictly scoped to the task; avoid drive-by edits to unrelated code or formatting.
   - Handle boundary conditions and failure paths explicitly—never silently swallow errors or use placeholder/stub logic unless explicitly requested.

4. **Write tests alongside the implementation**
   - Cover the happy path, boundary/empty cases, and expected failure modes using the repository's existing test framework and helpers.
   - Assert real behavioral outcomes rather than mocking away the logic under test.

5. **Run all available checks**
   - Execute the project's formatter/linter, typechecker/compiler, and relevant test suite after your final edit.
   - Fix all failures and compiler/linter warnings introduced by your changes.

6. **Self-audit the full diff**
   - Inspect the complete diff (`git diff` / `git status` when in git) for stray debug logs, dead code, unintended file changes, or hardcoded secrets.

## Load On Demand

Read [Implementation Guardrails](./references/implementation-guardrails.md) when onboarding to an unfamiliar codebase, structuring vertical slices, or verifying test and diff hygiene.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Every requirement and acceptance criterion is implemented in production code without TODOs or stubs.
- [ ] Tests cover normal, boundary, and error paths and pass after the final edit.
- [ ] Formatter, linter, typechecker, and build pass with zero newly introduced errors.
- [ ] Diff is clean, minimal, and contains no unrelated changes or leftover debug artifacts.

## Failure Modes to Avoid

- Guessing build/test commands or coding conventions instead of inspecting project configuration and sibling code.
- Making large unverified batches of edits before running tests or the compiler.
- Relaxing assertions, skipping tests, or suppressing lint/type errors to make checks appear green.
- Leaving silent catch blocks, partial implementations, or out-of-scope refactors mixed into a feature diff.
