# Skill Foundry — Universal Agent Installation (`INSTALL.md`)

Paste this file or URL into **Antigravity**, **Claude Code**, **Codex CLI**, **Cursor**, or **Gemini CLI** and ask your agent: *"Read `INSTALL.md` and install Skill Foundry for my harness."*

## 1. Clone & Install

```bash
git clone https://github.com/VAMFI/skill-foundry.git
cd skill-foundry
./install.sh --harness all
```

Supported `--harness` targets:
- `antigravity` (default): installs engine plugin to `~/.gemini/config/plugins/skill-foundry` + git-backed `~/.gemini/config/plugins/learned-skills`.
- `claude`: installs `/skill-foundry` skill + scripts to `~/.claude/skills/skill-foundry` + shared `learned-skills`.
- `codex`: installs `/skill-foundry` skill + scripts to `~/.codex/skills/skill-foundry` + shared `learned-skills`.
- `cursor`: installs `/skill-foundry` skill + scripts to `~/.cursor/skills/skill-foundry` + shared `learned-skills`.
- `gemini`: installs `/skill-foundry` skill + scripts to `~/.gemini/skills/skill-foundry` + shared `learned-skills`.
- `all`: installs Antigravity plus any detected Claude Code, Codex, Cursor, or standalone Gemini CLI directories.

Optional flags:
- `--opt-in-contribute`: enable opt-in community PR submissions (default: `false`).
- `--opt-in-auto-sync`: enable opt-in updates for subscribed skills (default: `false`).
- `--append-instructions`: idempotently append/install the compact `skill-foundry-loop` block into `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.cursor/rules/skill-foundry.mdc`, or `~/.gemini/GEMINI.md`.

## 2. Print Loop & Subagent Prompts for Any Harness

```bash
python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py prompt --harness claude
python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py prompt --subagent-only
```

## 3. Optional: Add a Private Organizational or Partner Registry

```bash
python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py registry add my-org \
  --repo my-org/agent-skills --tier org --auth-env MY_ORG_SKILLS_TOKEN
```

## 4. Verify Installation & Calm Human Review Queue

```bash
python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py config --show
python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py doctor
python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py review
python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py search "design" --offline
```
(For standalone installs, swap in `~/.claude/skills/...`, `~/.codex/skills/...`, `~/.cursor/skills/...`, or `~/.gemini/skills/...`.)

## 5. Single-Tag Usage in Any Session

Invoke `/skill-foundry` (or `$skill-foundry` in Codex, or say *"use skill-foundry-loop"*) before any multi-step job so both main agents and spawned subagents reuse or distill vetted skills on the fly.

## 6. Clean Uninstall

```bash
rm -rf ~/.gemini/config/plugins/skill-foundry ~/.claude/skills/skill-foundry ~/.codex/skills/skill-foundry ~/.cursor/skills/skill-foundry ~/.gemini/skills/skill-foundry
```
Your `~/.gemini/config/plugins/learned-skills` git repo and any skills you created are preserved until you remove them explicitly.
