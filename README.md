# Skill Foundry (`VAMFI/skill-foundry`)

**Stop letting agents wing 30-step jobs—or drown in 200 static skills.**

Skill Foundry is an open-source (MIT), harness-agnostic, self-evolving skill engine and federated registry ([vamfi.org/skill-foundry](https://vamfi.org/skill-foundry/)) for **Antigravity**, **Claude Code**, **Codex CLI**, **Cursor**, **Gemini CLI**, and custom agent runtimes.

Tag `/skill-foundry` once to run a closed procedural loop:

1. **Inward-to-Outward Lookup (`local -> org -> partner -> public`):** Searches local harness skills and configured federated registries (`registry/index.json`) first.
2. **Verified 1-Skill Pull:** `foundry.py install <skill>` fetches *just that one vetted skill*, verifies its SHA-256 against the registry manifest (plus optional `--ref <tag-or-sha>` pinning), and records `upstream_commit` in `.foundry-meta.json`.
3. **Research & Distill Missing Know-How:** When no reusable skill exists, an isolated `skill-architect` subagent (or inline primary-source workflow) distills official specs into a `<= 150`-line `SKILL.md` with cited `references/sources.md`, validates safety, and commits to git.
4. **Non-Destructive Local Evolution:** Passive `PostToolUse` telemetry records skill loads and tool errors; `evolve-skill` patches stale steps locally with instant `git revert`, and `foundry.py sync --apply` refuses to clobber committed local evolutions unless `--force` is passed.
5. **Opt-In Federated Compounding:** Sharing is **off by default**. When opted in, `contribute-skill` enforces `--strict-community` across **all** UTF-8 files, blocks outward cross-tier promotion without `--confirm`, shows the full unified diff + email/internal-host warnings in `--dry-run`, and opens a CI-gated Pull Request.

## Quick Start (30 Seconds)

```bash
git clone https://github.com/VAMFI/skill-foundry.git
cd skill-foundry
./install.sh --harness all
```

Or paste [`INSTALL.md`](./INSTALL.md) into any coding agent and ask it to install Skill Foundry for your harness.

### Works Across Agent Harnesses

| Harness | What `./install.sh` Installs | Always-On Activation File | Single-Tag Usage |
| :--- | :--- | :--- | :--- |
| **Antigravity** | Full engine plugin (`~/.gemini/config/plugins/skill-foundry`) + git-backed `learned-skills` | Built-in (`rules/AGENTS.md` + `PreToolUse`/`PostToolUse` hooks) | `/skill-foundry` or `/acquire-skill` |
| **Claude Code** | `~/.claude/skills/skill-foundry` + shared `learned-skills` | Drop in [`harness/CLAUDE.md`](./harness/CLAUDE.md) (or `--append-instructions`) | `/skill-foundry` |
| **Codex CLI** | `~/.codex/skills/skill-foundry` + shared `learned-skills` | Drop in [`harness/AGENTS.md`](./harness/AGENTS.md) (or `--append-instructions`) | `/skill-foundry` or `$skill-foundry` |
| **Cursor / Gemini CLI / Custom** | Point to [`INSTALL.md`](./INSTALL.md) | Copy [`harness/AGENTS.md`](./harness/AGENTS.md) into repo `AGENTS.md` | *"Use skill-foundry for this job"* |

## Federated Collective Intelligence (`v1.2`)

Run private organizational or partner registries alongside the 39-skill public commons without forking away from the protocol:

```bash
FOUNDRY="python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py"

# Add a sovereign private org registry (token read from env at runtime, never saved to disk)
$FOUNDRY registry add acme-org --repo acme/agent-skills --tier org --auth-env ACME_SKILLS_TOKEN
$FOUNDRY registry list
$FOUNDRY search "incident postmortem"      # Searches local -> org -> partner -> public
$FOUNDRY install sdlc-debug --ref v1.2.0 --expected-sha256 <sha256>
```

Read the full architecture & roadmap in [`docs/FEDERATION_RFC.md`](./docs/FEDERATION_RFC.md).

## CLI Quick Reference

```bash
FOUNDRY="python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py"

$FOUNDRY config --opt-in-contribute true --opt-in-auto-sync true
$FOUNDRY search "app icon"                  # Search active local + federated registries (--limit 15)
$FOUNDRY doctor                             # Verify hooks, duplicate skills, startup budget & learned skills
$FOUNDRY install human-centered-product-design
$FOUNDRY validate path/to/skill --strict-community
$FOUNDRY commit my-skill --kind fix --summary "Fix iOS RGB export gate"
$FOUNDRY telemetry-report --days 30         # Review load counts, CLI calls & post-load error friction
$FOUNDRY sync [--apply] [--force]           # Protects committed local evolutions by default
$FOUNDRY contribute my-skill --dry-run      # Prints full unified diff + PII warnings
```

## Security & Context-Budget Guardrails

- **All-file static validation:** Scans every UTF-8 file (all extensions, not just `.md`/`.py`) and rejects unexpected binary files, hardcoded OS home paths, secret prefixes, private IPs, hidden Unicode, prompt-injection phrases, symlinks, and `curl | sh`.
- **Integrity & sovereignty gates:** `install` verifies manifest SHA-256 and supports `--ref` pinning; `sync --apply` refuses to overwrite committed local divergence; `contribute` blocks outward `org -> public` promotion without `--confirm`.
- **Zero-dependency Python 3 stdlib:** Runs out of the box anywhere Python 3 and Git exist.

## Project Links

- **Website & 39-Skill Registry Explorer:** https://vamfi.org/skill-foundry/
- **Federation & Collective Intelligence RFC:** [docs/FEDERATION_RFC.md](./docs/FEDERATION_RFC.md)
- **Contributing Guide:** [CONTRIBUTING.md](./CONTRIBUTING.md)
- **Security & Threat Model:** [SECURITY.md](./SECURITY.md)

## Acknowledgments

Special thanks to **Derek (`@MrFreePress`)** for contributing [`community-skill-quality-assurance`](./registry/skills/community-skill-quality-assurance/SKILL.md) (our first external community skill, with a 12-case synthetic behavioral test matrix) and for the thoughtful first-draft security & scalability review that drove the **v1.2** hardening and federated multi-registry design.

## License

MIT — Copyright (c) 2026 VAMFI. See [LICENSE](./LICENSE).
