---
name: skill-foundry
description: >-
  Single-tag orchestrator (/skill-foundry) for any agent harness (Antigravity,
  Claude Code, Codex CLI, Cursor, Gemini CLI, custom runtimes). Maps specialized
  steps, searches local and federated registries, installs hash-verified skills
  or distills from primary sources, evolves on friction, and shares opt-in PRs.
license: MIT
metadata:
  author: VAMFI
  version: "1.2.0"
  tags: [meta, skill-foundry, cross-harness, federation, orchestrator]
---

# Skill Foundry (`/skill-foundry`)

One tag to run the full self-evolving skill loop inside any agent harness before and during a complex multi-step job.

## 1. Resolve CLI Path Across Harnesses

Locate `foundry.py` in order (use the first path that exists):
- `~/.gemini/config/plugins/skill-foundry/scripts/foundry.py` (Antigravity)
- `~/.claude/skills/skill-foundry/scripts/foundry.py` (Claude Code)
- `~/.codex/skills/skill-foundry/scripts/foundry.py` (Codex CLI)
- `./plugin/scripts/foundry.py` (local repo checkout)

## 2. Decompose & Search Inward-to-Outward (`local -> org -> partner -> public`)

1. Break the multi-step task into specialized sub-jobs (architecture, platform compliance, ops, design, testing, etc.).
2. Search local skills and configured federated registries first:
   ```bash
   python3 <foundry.py> search "<topic>"
   ```
3. **If a local skill matches:** Read its `SKILL.md` and apply it directly.
4. **If a federated/community registry skill matches:** Pull *only* that skill with manifest SHA-256 verification (plus optional `--ref <tag-or-sha>`):
   ```bash
   python3 <foundry.py> install <skill-name>
   ```
   Read `~/.gemini/config/plugins/learned-skills/skills/<skill-name>/SKILL.md` and apply it.

## 3. Research & Distill Only Missing Reusable Skills

Only forge a new skill when the step is (a) specialized and non-trivial, (b) reusable across future tasks, and (c) absent locally, in federated registries, and in Marketplace.
- If `skill-architect` subagent is available (Antigravity), delegate research + distillation to it so your main context stays clean.
- Otherwise run time-boxed primary-source web research (official specs/docs over blogs; synthesize in your own words; cite URLs in `references/sources.md`), write `~/.gemini/config/plugins/learned-skills/skills/<skill-name>/SKILL.md` (`<= 150` lines), and run:
  ```bash
  python3 <foundry.py> validate ~/.gemini/config/plugins/learned-skills/skills/<skill-name> --strict-community
  python3 <foundry.py> commit <skill-name> --kind feat --summary "Distill <skill-name> from primary sources"
  ```

## 4. Evolve on Real Friction & Share Opt-In

1. **On observed failure/staleness in `learned-skills`:** Classify universal flaw vs. repo quirk; patch and prune `SKILL.md` (`<= 150` lines), validate, and commit (`--kind fix --evidence "..."`). `foundry.py sync --apply` preserves committed local evolutions unless `--force` is passed.
2. **Opt-in federated share:** Check `python3 <foundry.py> config --show`. Only when `opt_in_contribute` is `true` (or explicitly confirmed, including outward tier promotion), inspect the full unified diff via `--dry-run` before opening a PR:
   ```bash
   python3 <foundry.py> contribute <skill-name> --dry-run
   python3 <foundry.py> contribute <skill-name>
   ```
