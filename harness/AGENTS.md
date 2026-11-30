<!-- skill-foundry:start -->
# Skill Foundry — `skill-foundry-loop`

Run the **3-second Domain Gate** before specialized steps (and whenever `/skill-foundry` or `$skill-foundry` is invoked):
1. **Ask:** Does this step require repeatable domain, platform, UX/a11y, SEO, security, or SOP know-how? (Skip trivial single-line edits.)
2. **Search inward-to-outward (`local -> org -> partner -> public`):**
   `python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py search "<topic>"` (or `~/.codex/skills/skill-foundry/scripts/foundry.py` / `~/.claude/skills/skill-foundry/scripts/foundry.py`).
3. **Pull selectively:** Install matching community skills on demand (`foundry.py install <name>`) with SHA-256 verification instead of bloating context.
4. **Distill & Evolve:** If missing and reusable, distill primary docs into a `<= 150`-line `SKILL.md` + `references/sources.md` inside `~/.gemini/config/plugins/learned-skills/skills/<name>/`, run `validate --strict-community`, and `commit`. Fix misfires locally (`commit --kind fix`).
5. **Subagent Carry-Forward:** Include `foundry.py search "<topic>"` (or local distillation) in spawned subagent prompts so subagents reuse and improve skills too.
6. **Calm Review & Opt-In PRs:** Never nag mid-run or push upstream silently. Summarize new/updated skills via `foundry.py review` at completion; preview PRs with `foundry.py contribute <name> --dry-run` only when opted in or explicitly confirmed.
<!-- skill-foundry:end -->
