<!-- skill-foundry:start -->
# Skill Foundry — `skill-foundry-loop` (Claude Code)

Activate `/skill-foundry` cleanly during multi-step work and spawned subagents:
1. **3-Second Domain Gate:** Before specialized architecture, compliance, UX, security, or SOP steps, pause and ask whether an existing or distilled skill would improve quality now and reuse later.
2. **Search & Pull (`local -> org -> partner -> public`):**
   `python3 ~/.claude/skills/skill-foundry/scripts/foundry.py search "<topic>"` -> pull only needed skills (`foundry.py install <name>` with SHA-256 verification) into shared `learned-skills`.
3. **Distill & Evolve Safely:** Missing reusable SOP -> research primary docs, write `<= 150`-line `SKILL.md` + `references/sources.md`, run `validate --strict-community`, and `commit`. Patch misfires locally (`commit --kind fix`).
4. **Subagent Carry-Forward:** Pass a 2-line reminder to Task/subagents (`foundry.py prompt --subagent-only`) so delegated runs follow the same lookup/distill discipline.
5. **Calm Review & Opt-In Community PRs:** Batch-surface changes via `foundry.py review` at wrap-up; share via `foundry.py contribute <name> --dry-run` only when `opt_in_contribute` is `true` or explicitly confirmed.
<!-- skill-foundry:end -->
