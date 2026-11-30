---
name: agent-loop-skill-governance
description: >-
  Run a lightweight reasoning-loop gate across coding agents and spawned
  subagents so agents detect repeatable domain steps on the fly, reuse or
  distill <=150-line skills without context bloat, evolve from friction, and
  surface calm end-of-run human review and opt-in sharing checkpoints. Use when
  configuring agent harnesses (Antigravity, Claude Code, Codex, Cursor, Gemini
  CLI) or coordinating multi-step agentic loops.
license: MIT
metadata:
  author: VAMFI
  version: "1.0.0"
  tags: [meta, agents, orchestration, reasoning-loop, skill-foundry, governance]
---

# Agent-Loop Skill Governance (`skill-foundry-loop`)

Keep autonomous multi-step loops sharp across every agent and subagent without flooding startup context or interrupting humans mid-flow.

## Workflow

### 1. Run the 3-Second Domain Gate Before Each Step
Inside any planning or execution turn—even on a small sub-step—pause briefly and ask:
> *"Does this step require repeatable domain/platform/UX/compliance know-how, or an SOP worth reusing next time across harnesses?"*
- **Skip cleanly** for trivial one-off edits, generic typos, or single-line lookups.
- **Engage** whenever platform APIs, security/a11y standards, SEO/GEO, publishing rules, build pipelines, or multi-step verification gates apply.

### 2. Search Inward-to-Outward & Protect Context Budget
1. Run `foundry.py search "<topic>"` across `local -> org -> partner -> public` registries.
2. **Found locally:** Read `SKILL.md` only when entering that step (lazy loading).
3. **Found in federated/public registry:** Pull only that skill with SHA-256 verification (`foundry.py install <name>`) and apply it.
4. **Missing & reusable:** Research official primary docs in an isolated subagent when available, distill a crisp `<= 150`-line `SKILL.md` + `references/sources.md` into `learned-skills`, validate (`foundry.py validate ... --strict-community`), and git-commit locally (`foundry.py commit <name> --kind feat --summary "..."`).

### 3. Propagate the Subagent Carry-Forward Directive
Whenever spawning any worker, researcher, reviewer, or subagent, include a compact 2-line directive in its prompt so subagents inherit the same discipline:
> *"Before any specialized domain step, search local/federated skills via `foundry.py search` (or distill/evolve concise <=150-line skills locally in `learned-skills`); return created/updated skill names cleanly."*

### 4. Evolve Locally Without Clobbering
- When an active `learned-skills` procedure fails or hits an edge case, classify root cause: keep repo-specific quirks in repo docs, and patch/prune universal flaws in `SKILL.md` (`foundry.py commit <name> --kind fix --evidence "..."`).
- Never auto-edit read-only curated/vendor skills silently; propose changes cleanly.

### 5. Calm Human Review & Opt-In Community Checkpoint (No Mid-Loop Nagging)
- Do **not** interrupt the user mid-task for every local skill creation or evolution—local git commits are safe and reversible.
- At natural run completion (or once `review_nudge_threshold` unreviewed skills accumulate), run `foundry.py review` and present a concise batch summary: what was built/refined locally, validation status, and optional opt-in sharing via `foundry.py contribute <name> --dry-run`.

## Verification Gate

- [ ] Every specialized domain step used an existing or freshly validated `<= 150`-line skill rather than improvisation.
- [ ] Spawned subagents received the 2-line Subagent Carry-Forward directive.
- [ ] Local creations/evolutions are committed to `learned-skills` and surfaced via `foundry.py review` at task wrap-up (never pushed upstream without opt-in/confirmation).
