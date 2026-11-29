# Release Comms Checklist

Reference templates for customer release notes, breaking-change advisories, and internal GTM/Support enablement.

## 1. Technical-to-Value Translation

| Raw Engineering Note | Customer-Ready Value Statement |
| :--- | :--- |
| *"Added idempotency keys to webhook retry pipeline"* | *"Eliminates duplicate order alerts during network retries (automatic, no setup needed)."* |
| *"Deprecated v1 `/export` endpoint"* | *"Action required by May 15: Migrate custom scripts from `/v1/export` to `/v2/export` (see 3-step guide)."* |

## 2. Customer Release Note Skeleton

```markdown
## [Feature / Release Title] — [Live / Beta / Rolling out YYYY-MM-DD]
**Who gets this:** [All plans / Pro+ / Admins only]

### What changed & why it matters
[1-2 sentences on concrete user benefit + how to access it in 1 click/step.]

### Action Required / Breaking Changes *(omit if none)*
- **What changes:** [Exact behavior shift]
- **Deadline:** [Date]
- **How to prepare:** [1, 2, 3 numbered steps + link to docs]
```

## 3. Internal Support & Sales FAQ Skeleton

1. **Eligibility & Pricing:** Which tiers/add-ons receive it? Any usage limits?
2. **How to Enable / Disable:** Self-serve toggle, admin setting, or support flag?
3. **Known Limitations (v1):** What is *explicitly* not supported yet so Sales doesn't overpromise?
4. **Top 3 Customer Questions + Short Answers.**
5. **Escalation Path:** Where bugs/edge cases go (`#channel` or owner).

## 4. Pre-Publish Verification Checklist

- [ ] Every capability claim matches shipped code/config (no roadmap wishes framed as live).
- [ ] Rollout dates, timezones, plan tiers, and opt-in steps are confirmed (missing items marked `[CONFIRM BEFORE SEND]`).
- [ ] Breaking changes appear above the fold with exact sunset date, affected endpoints/roles, and rollback/fallback notes.
- [ ] Help center links, screenshots, and support macros are ready before external announcement goes out.

