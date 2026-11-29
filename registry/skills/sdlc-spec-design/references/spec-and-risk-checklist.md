# Technical Spec & Risk Checklist

Reference guide for grounding engineering designs in real codebases and surfacing operational, compatibility, and failure risks before writing code.

## 1. Contract & Interface Matrix

Before finalizing any non-trivial API, schema, or cross-module design, verify:
- **Inputs & Validation:** Types, bounds, required vs. optional fields, encoding, and maximum payload sizes.
- **Outputs & Error Semantics:** Exact success shapes, typed error codes/status codes, and deterministic user/caller failure behavior.
- **Auth & Trust Boundaries:** Where caller identity, authorization, tenant isolation, and secret handling are enforced.
- **State & Persistence:** Ownership of source-of-truth state, indexes, constraints, and audit/timestamp fields.

## 2. Failure Mode, Concurrency & Idempotency Check

| Risk Vector | Questions to Answer in the Spec |
| :--- | :--- |
| **Partial Failure** | If step 2 of 3 fails, does state roll back cleanly or leave orphan records? |
| **Retries & Duplicates** | Are mutating endpoints/jobs idempotent via deterministic keys or unique constraints? |
| **Concurrency Races** | What happens when two requests/workers update the same record simultaneously (locks, optimistic versioning)? |
| **Timeouts & Backpressure** | What are upstream/downstream timeouts, bounded queue sizes, and graceful degradation paths? |

## 3. Migration & Rollback Strategy

For any persistent data, config, or public contract change:
1. **Expand-and-Contract:** Add new columns/fields as backward-compatible first; migrate readers/writers; drop old fields in a follow-up step.
2. **Rollback Safety:** Confirm reverting the application binary/release works cleanly against the migrated schema/data.
3. **Feature Gating:** Isolate risky paths behind a config/feature flag with clear kill-switch behavior.

## 4. Proportional Sizing Guide

- **Focused feature (1–3 files, local boundary):** Short design note (interfaces, edge cases, acceptance criteria).
- **Cross-module / schema / public API change:** Full spec covering contracts, failure modes, migration/rollback, and test matrix.

## 5. Compact Spec Skeleton

```markdown
# Design: [Feature / Change Name]
- **Context & Existing Constraints:** [Real files, schemas, or services inspected]
- **Assumptions & Open Decisions:** [Confirmed vs. assumed; irreversible questions flagged]
- **Contract / Schema Changes:** [Inputs, outputs, error codes, auth boundaries]
- **Edge Cases & Operational Risks:** [Concurrency, idempotency, retries, migration, rollback]
- **Acceptance Criteria & Test Plan:** [Testable outcomes mapped to unit/integration/e2e]
```

