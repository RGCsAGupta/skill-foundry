---
name: sdlc-refactor
description: >-
  Universal SOP for safe, behavior-preserving refactoring. Use when
  restructuring, simplifying, extracting, renaming, or reducing technical debt
  without changing external behavior. Do not use when adding features (use
  sdlc-implement) or fixing bugs (use sdlc-debug).
license: MIT
metadata:
  author: universal-sops
  version: "1.1.0"
  tags: [engineering, refactoring, legacy-code, characterization-tests, clean-code, sdlc]
---

# Safe Refactoring SOP

Improve internal structure and clarity while proving external behavior remains unchanged.

## Preconditions

- A concrete structural goal exists (e.g., eliminate duplication, flatten nesting, clarify module boundaries, rename for accuracy).

## Workflow

1. **Define behavioral invariants and target structure**
   - Identify every external contract that must remain identical: public signatures, return values, error types/messages, side effects, serialization formats, and performance constraints.
   - State the concrete structural improvement being made; stop if the refactor adds complexity without clear payoff.

2. **Lock behavior before changing production code**
   - Verify existing tests cover the target area; if coverage is missing or weak, write characterization tests first to pin current behavior.

3. **Separate structure from behavior**
   - Do not mix bug fixes, feature changes, or spec updates into a refactoring diff. If you discover a real bug, finish or pause the refactor and handle the bug in a separate step/change.

4. **Apply small, reversible, green steps**
   - Refactor in small increments, running tests/typechecks between steps so failures are immediately localized.
   - Update all callers, imports, types, and related comments/docstrings accurately; remove dead code left behind.

5. **Verify complexity actually decreased**
   - Confirm the resulting code is simpler, easier to read, and has fewer duplications or tighter boundaries than before.

6. **Run full verification and inspect the diff**
   - Run all relevant tests, typechecks, builds, and linters after the final edit.
   - Review the full diff to confirm zero unintended behavioral drift.

## Load On Demand

Read [Safe Refactoring Checklist](./references/safe-refactoring-checklist.md) when locking untested code with characterization tests, separating structural from behavioral edits, or auditing abstraction payoff.


Primary-source citations are listed in `references/sources.md`.
## Verification Gate (Definition of Done)

- [ ] Characterization/existing tests ran green before and after the refactor.
- [ ] Diff contains structural improvements only—no hidden behavioral changes or feature creep.
- [ ] All callers, references, types, and documentation affected by renames/moves are updated.
- [ ] Build, typecheck, linter, and test suite pass after the final edit.

## Failure Modes to Avoid

- Refactoring untested code without first adding characterization tests.
- Sneaking behavioral changes or bug fixes into a "cleanup" diff, making regressions hard to bisect.
- Creating over-abstracted wrappers or indirection layers that are harder to follow than the original code.
- Leaving orphaned helpers, stale comments, or unupdated references across the repo.
