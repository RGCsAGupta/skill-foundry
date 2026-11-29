# Security Policy & Threat Model

Agent skills (`SKILL.md`) act as operational instructions for agents with shell and file tools. Skill Foundry enforces defense-in-depth across local distillation, federated registries, and upstream contributions.

## Threat Model & Mitigations (`v1.2`)

| Risk | Implemented Controls |
| :--- | :--- |
| **Prompt injection & poisoned support files** | `skill-architect` synthesizes in its own words from primary sources; `validate_skill.py` and the Antigravity `PreToolUse` hook scan **every** UTF-8 file (regardless of extension) and block invisible/bidi Unicode (`\u200b`–`\u200f`, `\u202a`–`\u202e`), override phrases, `curl \| sh` / credential lookups, and unexpected binary files in `--strict-community`. |
| **Accidental PII, path, or secret leakage** | `opt_in_contribute` defaults to `false`. `validate_skill.py --strict-community` rejects hardcoded OS user paths, API key/token prefixes (`ghp_`, `gho_`, `sk-`, `AIza`, `AKIA`, private key blocks), and private LAN IPs. `foundry.py contribute --dry-run` prints the **full unified diff** plus email and internal-hostname review warnings before PR creation. |
| **Sovereign / private IP leakage across tiers** | Skills installed from `org`, `partner`, or `commercial` registries record `upstream_tier` in `.foundry-meta.json`. Outward promotion to a broader tier is refused unless `--confirm` is explicitly provided. Private registry auth tokens come strictly from env vars (`auth_env`) at runtime and are never written to disk. |
| **Mutable branch / supply-chain drift** | `foundry.py install` supports `--ref <tag-or-sha>` pinning, verifies downloaded content SHA-256 against `registry/index.json` (or `--expected-sha256`), and fails closed on mismatch. |
| **Silent clobbering of local evolutions** | `foundry.py sync --apply` compares live SHA-256 against the installed baseline and refuses to overwrite committed local evolutions unless `--force` is passed. |
| **Symlink / path-traversal attacks** | `validate_skill.py` and `foundry.py` disallow symlinks, validate skill/registry names against strict kebab-case, and verify resolved paths stay inside the skill directory. |

## Reporting a Vulnerability

Please report suspected security issues or poisoned registry submissions by opening a private security advisory on GitHub or contacting VAMFI maintainers directly rather than posting live exploit payloads publicly.
