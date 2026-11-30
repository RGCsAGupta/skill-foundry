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
- `claude`: installs `/skill-foundry` skill + scripts to `~/.claude/skills/skill-foundry` + shared `~/.gemini/config/plugins/learned-skills`.
- `codex`: installs `/skill-foundry` skill + scripts to `~/.codex/skills/skill-foundry` + shared `~/.gemini/config/plugins/learned-skills`.
- `all`: installs for Antigravity plus any detected Claude Code / Codex directories.

Optional flags:
- `--opt-in-contribute`: enable opt-in community PR submissions (default: `false`).
- `--opt-in-auto-sync`: enable opt-in updates for subscribed skills (default: `false`).
- `--append-instructions`: idempotently append the compact activation block from `harness/CLAUDE.md` or `harness/AGENTS.md` into `~/.claude/CLAUDE.md` or `~/.codex/AGENTS.md`.

## 2. Optional: Add a Private Organizational or Partner Registry

```bash
python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py registry add my-org \
  --repo my-org/agent-skills --tier org --auth-env MY_ORG_SKILLS_TOKEN
```

## 3. Verify Installation

```bash
python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py config --show
python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py doctor
python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py search "design" --offline
```
(In Claude/Codex-only installs, use `~/.claude/skills/skill-foundry/scripts/foundry.py` or `~/.codex/skills/skill-foundry/scripts/foundry.py`.)

## 4. Single-Tag Usage in Any Session

Invoke `/skill-foundry` (or say *"use skill-foundry"*) before any complex multi-step job.

## 5. Clean Uninstall

```bash
rm -rf ~/.gemini/config/plugins/skill-foundry ~/.claude/skills/skill-foundry ~/.codex/skills/skill-foundry
```
Your `~/.gemini/config/plugins/learned-skills` git repo and any skills you created are preserved until you remove them explicitly.
