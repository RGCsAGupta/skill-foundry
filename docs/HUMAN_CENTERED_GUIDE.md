# Human-Centered Skill Foundry Guide (`skill-foundry-loop`)

Skill Foundry is built around one human-centered constraint: **agents should compound procedural know-how autonomously without nagging you mid-task—while humans stay firmly in charge of what enters teams and public commons.**

---

## 1. The `skill-foundry-loop` Mental Model

When you attach `/skill-foundry` once (or enable the compact always-on instruction block for your harness), your main agent and any spawned subagents run a lightweight **3-second Domain Gate** before non-trivial steps:

1. **Skip trivial work:** One-line edits, typos, and quick lookups execute immediately.
2. **Search first (`local -> org -> partner -> public`):** If a vetted skill exists, pull *only* that skill (`foundry.py install <name>`) with SHA-256 verification.
3. **Distill missing reusable SOPs silently into git:** Missing specialized knowledge is distilled from primary documentation into a `<= 150`-line `SKILL.md` + `references/sources.md`, checked by `--strict-community` validation, and committed to `~/.gemini/config/plugins/learned-skills`.
4. **Propagate Subagent Carry-Forward:** Spawned subagents receive a 2-line directive (`foundry.py prompt --subagent-only`) so delegated threads follow the same lookup/distill hygiene.
5. **Surface review calmly at wrap-up:** No modal approval popups after every step.

---

## 2. Why Review & Community Sharing Are Calm Batches

Frequent mid-loop confirmations create alert fatigue and train people to click "Yes" blindly. Instead:

- **Safe local sandbox:** Every new or evolved skill stays strictly on your machine inside `~/.gemini/config/plugins/learned-skills` under Git version control (`git revert` anytime).
- **Calm threshold nudges:** `cmd_commit` tracks unreviewed skills in `review-state.json` and prints a single non-blocking tip when your first local skill or `review_nudge_threshold` (default `3`, configurable via `foundry.py config --review-threshold N`) is reached.
- **60-second wrap-up review:**

```bash
FOUNDRY="python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py"

$FOUNDRY review                        # Inspect pending skills, line counts & strict checks
$FOUNDRY contribute <skill> --dry-run  # Read full unified diff + PII/internal-host warnings
$FOUNDRY review --mark-reviewed <skill>
```

---

## 3. Sharing With Your Team or the Public Community

- **Default privacy:** `opt_in_contribute` is `false` out of the box.
- **Sovereign tiers:** `foundry.py registry add my-org --repo org/skills --tier org --auth-env TOKEN` keeps proprietary skills inside private Git repositories. Outward `org -> public` promotion is blocked unless `--confirm` is explicitly supplied.
- **Community PRs:** Once `--dry-run` passes your eye and `--strict-community` passes automated scans, run `foundry.py contribute <skill>` to open a CI-gated Pull Request on `VAMFI/skill-foundry`.
