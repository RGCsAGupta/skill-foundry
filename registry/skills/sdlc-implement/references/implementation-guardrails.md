# Implementation Guardrails

Reference checklist for discovering repository toolchains, building in verifiable vertical slices, and keeping diffs clean.

## 1. Toolchain & Convention Discovery Order

Before writing code in an unfamiliar repository, inspect in order:
1. **Build & Test Manifests:** `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `Makefile`, CI workflows (`.github/workflows/`), or equivalent to discover exact test, lint, format, and typecheck commands.
2. **Sibling Modules & Tests:** Read 1–2 existing modules and their test files to mirror naming, error handling, logging, dependency injection, and test structure.
3. **Project Rules / Architecture Docs:** Check root `AGENTS.md`, `CONTRIBUTING.md`, or schema files for non-negotiable conventions.

## 2. Vertical-Slice Execution Discipline

- **Thin End-to-End Slices:** Wire a minimal working slice + test first, verify it passes, then expand edge cases—avoid writing 500 lines across 8 files before compiling or testing once.
- **Explicit Error Handling:** Never swallow exceptions, return silent dummy defaults on failure, or leave `TODO` stubs in production paths.
- **Scope Hygiene:** Fix only what the task requires; avoid opportunistic formatting churn or unrelated refactors inside feature diffs.

## 3. Test & Diff Hygiene Checklist

| Check | Standard |
| :--- | :--- |
| **Happy + Boundary + Failure** | Cover normal path, empty/boundary inputs, and expected failure/auth paths |
| **Real Assertions** | Assert observable behavior/outputs—never mock away the core unit under test |
| **No Test-Harness Cheating** | Never weaken existing assertions or alter shared test configs to make failures pass |
| **Clean Diff** | Strip temporary `print`/`console.log`, unused imports, dead variables, and scratch files |
| **Post-Edit Verification** | Re-run formatter, linter, typechecker, and relevant tests *after* the final edit |

## 4. Common Stack-Agnostic Implementation Traps

- **Silent Dependency Churn:** Do not add new packages or edit lockfiles when existing standard library or repo utilities already solve the problem.
- **Unchecked External Inputs:** Validate untrusted payloads, file paths, query params, and env vars at system boundaries with explicit error messages.
- **Partial State Mutations:** Wrap multi-step writes in transactions or atomic file/state updates so failed mid-flight steps do not corrupt state.
- **Stale Assumptions:** Never cite APIs, config keys, or helper signatures from memory—read the actual definition in the repo first.

## 5. Pre-Completion Self-Check

- [ ] All acceptance criteria implemented end-to-end with zero placeholders.
- [ ] New tests fail if the new logic is reverted and pass after the final edit.
- [ ] Formatter, linter, typechecker, and test suite ran after the last code edit.


