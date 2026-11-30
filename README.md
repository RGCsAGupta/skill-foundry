# Skill Foundry

[![Skill Foundry CI](https://img.shields.io/github/actions/workflow/status/VAMFI/skill-foundry/skill-ci.yml?branch=main&label=CI)](https://github.com/VAMFI/skill-foundry/actions/workflows/skill-ci.yml)
[![Release](https://img.shields.io/github/v/release/VAMFI/skill-foundry?display_name=tag)](https://github.com/VAMFI/skill-foundry/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-amber.svg)](./LICENSE)
[![Registry Skills](https://img.shields.io/badge/Public%20Skills-42%20vetted-brightgreen)](https://vamfi.org/skill-foundry/)
[![Dependencies](https://img.shields.io/badge/Python%203-stdlib%20only-blue)](./plugin/scripts/foundry.py)

**One unified `/skill-foundry` command so every coding agent and subagent searches, reuses, distills, evolves, and calmly shares vetted procedures—without context bloat.**

Skill Foundry is an open-source (**MIT**) initiative from [**VAMFI Inc.**](https://vamfi.org/) (founded by [Jay Patel](https://irenicj.dev)) supporting **Antigravity**, **Claude Code**, **Codex CLI**, **Cursor**, **Gemini CLI**, and custom runtimes.

---

## Why Skill Foundry Exists

Coding agents repeatedly re-discover platform quirks, accessibility rules, deployment checks, and multi-step SOPs from scratch—or drown their context window in dozens of static prompt files loaded up front.

Skill Foundry introduces **`skill-foundry-loop`**: a lightweight **3-second Domain Gate** embedded in your agent's reasoning loop and propagated to spawned subagents. Instead of winging complex domain steps or preloading 200 prompts, the agent looks up vetted procedures inward-to-outward (`local -> org -> partner -> public`), pulls only what the active step requires, distills missing know-how from primary docs into `<= 150`-line skills, evolves from real tool friction, and surfaces a calm batch review for human sign-off and opt-in community PRs.

- **Website & 42-Skill Registry Explorer:** https://vamfi.org/skill-foundry/
- **Founder's Engineering Essay:** https://irenicj.dev/skill-foundry
- **Human-Centered Operator Guide:** [`docs/HUMAN_CENTERED_GUIDE.md`](./docs/HUMAN_CENTERED_GUIDE.md)

---

## Prerequisites & 30-Second Quick Start

**Prerequisites:** `Python 3.10+`, `git`, and optional [`gh` CLI](https://cli.github.com/) (only needed when submitting opt-in Pull Requests). Zero external Python packages (`pip install` is never required).

```bash
git clone https://github.com/VAMFI/skill-foundry.git
cd skill-foundry
./install.sh --harness all
```

Verify your install and inspect the prompt snippet for any harness:

```bash
FOUNDRY="python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py"
$FOUNDRY doctor
$FOUNDRY search "accessibility" --offline
$FOUNDRY prompt --harness claude
```

> Or paste [`INSTALL.md`](./INSTALL.md) into any coding agent and ask: *"Read `INSTALL.md` and install Skill Foundry for my harness."*

---

## How `skill-foundry-loop` Works

```mermaid
flowchart LR
    A["User tags /skill-foundry"] --> B["3-Second Domain Gate"]
    B -->|Trivial edit| Z["Execute directly"]
    B -->|Domain or SOP step| C["Search: local -> org -> partner -> public"]
    C -->|Local match| D["Read SKILL.md lazily"]
    C -->|Registry match| E["Pull 1 skill + SHA-256 check"]
    C -->|Missing & reusable| F["Primary-source distill <=150 lines"]
    D & E & F --> G["Propagate 2-line Subagent Carry-Forward"]
    G --> H["Evolve locally on friction (git commit)"]
    H --> I["Calm wrap-up: foundry.py review"]
    I -->|Opt-in or --confirm| J["contribute --dry-run -> CI PR"]
```

---

## Supported Harnesses & Integrations

| Harness | Installed By `./install.sh` | Always-On / Loop Template | Single-Tag Trigger |
| :--- | :--- | :--- | :--- |
| **Antigravity** | `~/.gemini/config/plugins/skill-foundry` + hooks + `skill-architect` | Built-in [`plugin/rules/AGENTS.md`](./plugin/rules/AGENTS.md) | `/skill-foundry` or `/acquire-skill` |
| **Claude Code** | `~/.claude/skills/skill-foundry` + shared `learned-skills` | [`harness/CLAUDE.md`](./harness/CLAUDE.md) (`--append-instructions`) | `/skill-foundry` |
| **Codex CLI** | `~/.codex/skills/skill-foundry` + shared `learned-skills` | [`harness/AGENTS.md`](./harness/AGENTS.md) (`--append-instructions`) | `/skill-foundry` or `$skill-foundry` |
| **Cursor** | `~/.cursor/skills/skill-foundry` + shared `learned-skills` | [`harness/CURSOR.mdc`](./harness/CURSOR.mdc) (`--append-instructions`) | `/skill-foundry` or `skill-foundry-loop` |
| **Gemini CLI / Custom** | `~/.gemini/skills/skill-foundry` or [`INSTALL.md`](./INSTALL.md) | [`harness/GEMINI.md`](./harness/GEMINI.md) or `foundry.py prompt` | `/skill-foundry` or *"use skill-foundry-loop"* |

---

## Human-Centered Review & Community Sharing

Skill Foundry never interrupts mid-loop for every local file write and **never pushes upstream silently** (`opt_in_contribute` defaults to `false`).

1. **Agents build/evolve locally in git:** Every distilled or fixed skill lives safely in `~/.gemini/config/plugins/learned-skills/skills/<name>/` and can be reverted anytime.
2. **Calm review checkpoint:** Once `review_nudge_threshold` (default `3`) unreviewed skills accumulate—or whenever you finish a session—review everything cleanly in one glance:

```bash
$FOUNDRY review                           # List pending skills + --strict-community checks
$FOUNDRY review --mark-reviewed <skill>   # Clear reviewed local skills
$FOUNDRY contribute <skill> --dry-run     # Inspect full unified diff & PII warnings
$FOUNDRY contribute <skill>               # Open a CI-gated PR (opt-in only)
```

---

## Federated Collective Intelligence

Organizations, partner networks, and teams can operate sovereign private Git registries layered over the 42-skill public commons without forking away from Skill Foundry:

```bash
$FOUNDRY registry add acme-org --repo acme/agent-skills --tier org --auth-env ACME_SKILLS_TOKEN
$FOUNDRY registry list
$FOUNDRY search "incident postmortem"            # Searches local -> org -> partner -> public
$FOUNDRY install sdlc-debug --ref v1.3.0 --expected-sha256 <sha256>
```

Read the full specification in [`docs/FEDERATION_RFC.md`](./docs/FEDERATION_RFC.md).

---

## CLI Reference

| Command | Purpose |
| :--- | :--- |
| `search "<topic>"` | Rank local skills plus configured federated registries inward-to-outward |
| `install <skill> [--ref ...] [--expected-sha256 ...]` | Pull one skill via git sparse checkout and verify manifest SHA-256 |
| `validate <path> [--strict-community]` | Enforce `<= 150`-line budget, frontmatter, portability, and all-file safety checks |
| `commit <skill> --kind feat\|fix --summary "..."` | Validate locally, append `references/CHANGELOG.md`, commit, and queue calm review |
| `review [--mark-reviewed <skill>]` | Audit unreviewed local skills and show strict readiness + opt-in share commands |
| `prompt [--harness ...] [--subagent-only]` | Print harness loop snippet or 2-line Subagent Carry-Forward directive |
| `sync [--apply] [--force]` | Check or apply upstream updates while protecting committed local divergence |
| `contribute <skill> [--dry-run] [--confirm]` | Preview full unified diff + PII scan and open an opt-in CI-gated PR |
| `telemetry-report [--days 30]` / `doctor` | Summarize skill loads, friction rates, hook health, and startup skill budget |

---

## Security & Privacy Guardrails

- **All-UTF-8 static scanner:** Scans every text file regardless of extension; rejects unexpected binaries, hardcoded OS home paths, secret prefixes, private LAN IPs, hidden zero-width/bidi Unicode, prompt-injection phrases, symlinks, and `curl | sh`.
- **Supply-chain integrity:** `install` verifies manifest SHA-256 and `registry/CHECKSUMS.sha256`; `--ref` pins immutable commits/tags while reading that commit's manifest.
- **Sovereignty protection:** Outward promotion (`org`/`partner` -> `public`) requires explicit `--confirm`; private auth tokens come strictly from env vars (`--auth-env`) at runtime.

See [`SECURITY.md`](./SECURITY.md) for the full threat model.

---

## Contributing, Tests & Roadmap

Contributions of validated skills, engine hardening, and harness adapters are welcome! Read [`CONTRIBUTING.md`](./CONTRIBUTING.md) first, then run the full test and registry checks locally:

```bash
python3 -m unittest discover -s tests -v
for s in plugin/skills/* registry/skills/*; do [ -d "$s" ] && python3 plugin/scripts/validate_skill.py "$s" --strict-community; done
python3 plugin/scripts/foundry.py build-index registry --check
```

**Roadmap:**
- Signed attestation bundles & maintainer review badges for partner/commercial registries ([Federation RFC](./docs/FEDERATION_RFC.md)).
- Aggregate opted-in telemetry summaries (help maintainers prune stale community skills).
- Native community skill quality-assurance presets integrated into CI previews.

---

## Acknowledgments

Special thanks to **Derek (`@MrFreePress`)** for contributing [`community-skill-quality-assurance`](./registry/skills/community-skill-quality-assurance/SKILL.md) ([PR #1](https://github.com/VAMFI/skill-foundry/pull/1)) and the thoughtful security & scalability review that drove Skill Foundry's federation and hardening design.

## License

MIT License — Copyright (c) 2026 **VAMFI Inc.** ([vamfi.org](https://vamfi.org/)). See [`LICENSE`](./LICENSE).
