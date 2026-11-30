---
name: skill-foundry
description: >-
  Single-tag orchestrator (/skill-foundry) for any agent harness (Antigravity,
  Claude Code, Codex CLI, Cursor, Gemini CLI, custom runtimes). Runs
  skill-foundry-loop before specialized steps and inside spawned subagents,
  searches local and federated registries, installs SHA-256 verified skills or
  distills primary-source SOPs, evolves on friction, and surfaces calm review.
license: MIT
metadata:
  author: VAMFI
  version: "1.3.0"
  tags: [meta, skill-foundry, cross-harness, skill-foundry-loop, federation, orchestrator]
---

# Skill Foundry (`/skill-foundry`) — `skill-foundry-loop`

One unified command for any coding agent or subagent to discover, reuse, create, evolve, and calmly share procedural know-how without context bloat.

## 1. Resolve CLI Path Across Harnesses

Locate `foundry.py` in order (use the first path that exists):
- `~/.gemini/config/plugins/skill-foundry/scripts/foundry.py` (Antigravity)
- `~/.claude/skills/skill-foundry/scripts/foundry.py` (Claude Code)
- `~/.codex/skills/skill-foundry/scripts/foundry.py` (Codex CLI)
- `~/.cursor/skills/skill-foundry/scripts/foundry.py` (Cursor)
- `~/.gemini/skills/skill-foundry/scripts/foundry.py` (Gemini CLI)
- `./plugin/scripts/foundry.py` (local repo checkout)

## 2. Run the 3-Second Domain Gate (`skill-foundry-loop`)

Before any non-trivial step—even a small intermediate sub-step—pause briefly and ask:
> *"Does this step involve repeatable domain, platform, UX/a11y, SEO, security, or multi-step SOP knowledge where a tested skill makes output cleaner now and reusable next time?"*
- Skip for trivial one-line edits or repo-specific typos.
- Engage on repeatable domain work by running **Search -> Pull -> Forge -> Evolve**:
  1. Search inward-to-outward (`local -> org -> partner -> public`):
     ```bash
     python3 <foundry.py> search "<topic>"
     ```
  2. **Found locally:** Read `SKILL.md` only when entering that step (keep startup context lean).
  3. **Found in federated/public registry:** Pull *only* that skill with manifest SHA-256 verification:
     ```bash
     python3 <foundry.py> install <skill-name>
     ```
     Read `~/.gemini/config/plugins/learned-skills/skills/<skill-name>/SKILL.md` and apply it.

## 3. Subagent Carry-Forward (Propagate to Every Worker)

Whenever spawning a subagent or teammate during a `/skill-foundry` run, append this 2-line directive (or print via `python3 <foundry.py> prompt --subagent-only`):
> *"Before any specialized domain step, run `foundry.py search "<topic>"` (or distill/evolve a concise <=150-line skill locally in `learned-skills`); report created/updated skills back cleanly."*

## 4. Distill Only Missing Reusable SOPs & Evolve From Friction

Only forge when (a) specialized domain know-how applies, (b) it is reusable across runs/harnesses, and (c) no local, federated, or Marketplace skill covers it.
- Prefer an isolated subagent (`skill-architect` in Antigravity) for web research + synthesis so main context stays clean; cite official docs in `references/sources.md`, keep `SKILL.md <= 150` lines, and validate + commit locally:
  ```bash
  python3 <foundry.py> validate ~/.gemini/config/plugins/learned-skills/skills/<skill-name> --strict-community
  python3 <foundry.py> commit <skill-name> --kind feat --summary "Distill <skill-name> from primary sources"
  ```
- **On real friction:** Fix universal gaps locally (`--kind fix --evidence "..."`); keep repo quirks inside repo docs. `foundry.py sync --apply` protects committed local evolutions unless `--force` is passed.

## 5. Calm Human Review & Opt-In Community Checkpoint (No Nagging)

Do **not** interrupt mid-loop for every local skill commit. At natural run completion (or when pending review count hits `review_nudge_threshold`), surface a calm batch review:
```bash
python3 <foundry.py> review
python3 <foundry.py> contribute <skill-name> --dry-run
```
Open an upstream PR (`contribute <skill-name>`) **only** when `opt_in_contribute` is `true` or the user explicitly confirms (including outward cross-tier promotions).
