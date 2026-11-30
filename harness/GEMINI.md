<!-- skill-foundry:start -->
# Skill Foundry — `skill-foundry-loop` (Gemini CLI)

Before executing any repeatable domain, platform, UX/a11y, security, or multi-step SOP task:
1. **3-Second Domain Gate:** Ask whether this step benefits from an existing skill or a concise reusable SOP.
2. **Search & Pull (`local -> org -> partner -> public`):**
   `python3 ~/.gemini/skills/skill-foundry/scripts/foundry.py search "<topic>"` and `install <name>` (SHA-256 verified) into shared `~/.gemini/config/plugins/learned-skills`.
3. **Distill & Evolve:** Keep `SKILL.md <= 150` lines with cited `references/sources.md`, run `validate --strict-community`, and `commit` locally.
4. **Subagent Carry-Forward & Calm Review:** Propagate `foundry.py prompt --subagent-only` to subagents; run `foundry.py review` at task wrap-up and share via `contribute --dry-run` only on opt-in/confirmation.
<!-- skill-foundry:end -->
