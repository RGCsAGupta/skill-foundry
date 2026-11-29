# Safe Refactoring Checklist

Reference guide inspired by Martin Fowler (*Refactoring*) and Michael Feathers (*Working Effectively with Legacy Code*) for behavior-preserving structural changes.

## 1. Behavioral Invariants to Lock First

Before restructuring code, explicitly verify what external behavior must stay identical:
- Public function/class/endpoint signatures and return shapes.
- Error types, error codes, and edge-case semantics (null, empty, boundary values).
- Side effects (DB writes, events emitted, file I/O, ordering guarantees).
- Performance/memory bounds on hot paths.

## 2. Characterization-Test Strategy

When refactoring code with weak or missing test coverage:
1. Write **characterization tests** exercising current inputs, edge cases, and error paths *before* touching production code.
2. Confirm all characterization tests pass against the untouched implementation.
3. Keep refactoring steps small enough that tests stay green after every incremental edit.

## 3. Structural vs. Behavioral Separation

| Rule | Why It Matters |
| :--- | :--- |
| **Never mix bugfixes/features into a refactor** | Mixing makes regressions hard to bisect and invalidates invariant checks |
| **Update all callers, types & docs** | Partial renames or stale docstrings create silent confusion for future maintainers |
| **Delete dead code immediately** | Keeping unused old paths "just in case" doubles maintenance surface |

## 4. Complexity Payoff Audit

Confirm the refactor genuinely improved the codebase:
- Fewer duplicated branches, shallower nesting via early returns, clearer module boundaries, or more accurate naming.
- Reject premature over-abstraction (e.g., wrapping a 5-line block used once in three layers of indirection).

## 5. Safe Refactoring Sequence

1. Run baseline tests + typecheck + lint (must be green or documented).
2. Add characterization tests if current behavior is under-tested.
3. Execute one cohesive structural transformation (extract, inline, rename, consolidate).
4. Update all callers, imports, types, and docstrings/comments affected by the move.
5. Re-run tests + typecheck + lint; repeat until structural goal is met, then audit full `git diff`.

