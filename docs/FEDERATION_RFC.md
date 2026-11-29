# RFC: Harness-Agnostic Federated Collective Intelligence (`Skill Foundry v1.2+`)

- **Status:** Draft for Partner & Community Alignment (v1.2 core implemented; Phases 2–5 roadmap open)
- **Repository:** https://github.com/VAMFI/skill-foundry
- **Website & Registry Explorer:** https://vamfi.org/skill-foundry/
- **License:** MIT (core engine & public commons)

---

## 1. Thesis: Collective Intelligence Without Model Retraining

Individual coding and operational agents repeatedly hit the same obstacles, re-read the same docs, and make the same mistakes. **Skill Foundry** turns procedural discovery into a shared, version-controlled asset: when one authorized agent solves and verifies a complex multi-step workflow, every eligible agent across any harness can retrieve that exact skill on demand instead of rediscovering it from scratch.

Critically, **the underlying LLM does not change—the procedural substrate around it compounds.**

---

## 2. Five-Tier Federated Topology (`Local → Org → Partner → Commercial → Public`)

A single global public repo cannot serve sensitive internal operations, partner IP, and open-source commons at once. Skill Foundry separates **sovereign boundaries** from **collective sharing**:

| Tier | Scope & Ownership | Search Order | Implemented in `v1.2` vs. Roadmap |
| :--- | :--- | :---: | :--- |
| **1. Local** | Individual machine (`learned-skills` git repo + workspace `.agents/`) | **1st** | **Implemented (`v1.0+`)** |
| **2. Organizational** | Private company/team Git registry (`tier: "org"`, `auth_env`) | **2nd** | **Implemented (`v1.2`)** via `foundry.py registry add` |
| **3. Partner** | Approved partner network registry (`tier: "partner"`, `auth_env`) | **3rd** | **Implemented (`v1.2`)** via `foundry.py registry add` |
| **4. Commercial** | Licensed subscriber skill packs (`tier: "commercial"`) | **4th** | **Config tier ready (`v1.2`)**; billing/entitlement API in Phase 4 |
| **5. Public Commons** | Open-source master registry (`VAMFI/skill-foundry`, MIT) | **5th** | **Implemented (`v1.0+`)**, 39 seeded skills |

### Sovereign Rules
1. **Inward-to-outward lookup:** `foundry.py search` ranks closer, higher-trust tiers (`local > org > partner > commercial > public`) above broader ones on matching scores.
2. **Default-off outward promotion:** Skills originating in `org`, `partner`, or `commercial` tiers are blocked by `foundry.py contribute` from promoting outward to a broader tier unless `--confirm` is explicitly passed alongside strict sanitization.
3. **Zero tokens on disk:** Private registry access reads an environment variable name (`auth_env`) at runtime (`Authorization: Bearer $TOKEN`) and never persists secrets in `config.json` or `.foundry-meta.json`.

---

## 3. Security, Integrity & Competence Model

| Threat | Implemented Controls (`v1.2`) | Planned Controls (Phases 2–5) |
| :--- | :--- | :--- |
| **Skill poisoning / prompt injection** | `validate_skill.py --strict-community` + Antigravity `PreToolUse` hook scan **every** UTF-8 file (all extensions) + reject unexpected binaries, zero-width Unicode, override phrases, and `curl \| sh`. | Sandboxed behavioral execution tests & restricted capability manifests per skill. |
| **PII / secret / IP leakage** | `opt_in_contribute: false` by default; hardcoded home paths, secret prefixes, and private IPs blocked; `contribute --dry-run` prints **full unified diff** + email/internal-host review warnings. | Automated LLM/DLP secondary review gate & org human-approval inbox. |
| **Mutable branch / supply-chain drift** | `install` verifies downloaded content `sha256` against `registry/index.json` (or `--expected-sha256`), supports `--ref <tag-or-sha>` pinning, and records `upstream_commit`. | Signed release manifests (Sigstore/GPG) & immutable release tags. |
| **Silent local-evolution overwrite** | `sync --apply` checks both git dirty state AND committed SHA-256 divergence vs. installed baseline, refusing overwrite without `--force`. | 3-way structured skill merge helper. |
| **Syntax != Competence** | `registry/index.json` supports `has_sources` and `evidence` fields; `telemetry-report` surfaces post-load error friction locally. | Standardized per-skill eval harnesses (`evals/`) & verified utilization metrics. |

---

## 4. Harness-Agnostic Protocol Contract

Skill Foundry avoids vendor lock-in by requiring **only Python 3 standard library + Git + Markdown**:
- **Universal Entrypoint:** Any harness (Antigravity, Claude Code, Codex CLI, Cursor, Gemini CLI, Hermes, or custom agent runtimes) invokes `/skill-foundry` (or calls `foundry.py search|install|validate|commit|sync|contribute`) using the same `SKILL.md` + `registry/index.json` schema.
- **Selective 1-Skill Pull:** Agents pull only the single skill needed for the current task rather than loading an entire 200-skill pack into context.

---

## 5. Attribution & Ecosystem Governance Principles

- **Core stays MIT:** `VAMFI/skill-foundry` and its public registry remain MIT-licensed and free to fork, self-host, or extend.
- **Utilization over volume:** Any future partner reward or attribution model should weight **verified successful reuses and error-reduction outcomes**, never raw submission count (which incentivizes spam and duplicates).
- **Clean evolution path:** Start with Git-backed federated repos (`$0` infra, `v1.2`), then add a PostgreSQL/API catalog + behavioral CI runner only once active org/partner scale (>50 skills, >10 concurrent teams) justifies server ops.

---

## 6. Copy-Paste Alignment Prompt (Share With Your Team or Agent)

Paste this RFC link + prompt into any agent harness (Antigravity, Claude Code, Codex, Cursor, or ChatGPT) to align on your deployment architecture:

> **Prompt:**
> Read `https://raw.githubusercontent.com/VAMFI/skill-foundry/main/docs/FEDERATION_RFC.md` and `https://raw.githubusercontent.com/VAMFI/skill-foundry/main/plugin/scripts/foundry.py`.
>
> Activate `/skill-foundry` mindset and walk step by step through:
> 1. **What already exists vs. what needs building:** Separate the controls already shipped in `v1.2` (federated `registry add`, SHA-256 verification, `--ref` pinning, non-destructive `sync`, full-diff `contribute --dry-run`, all-text validator) from Phase 2–5 extensions.
> 2. **Participants & Trust Boundaries:** Are we designing for our own internal fleet, external partner/community agents, or a hybrid?
> 3. **Domain Scope:** Which non-coding workflows (ops, onboarding, infrastructure, compliance, domain playbooks) should become our first 20 validated skills?
> 4. **Ownership & Federation:** Define our exact `local -> org -> partner -> public` registry topology, reviewer ownership, and promotion approval gates.
> 5. **Next 30-Day PoC Plan:** Propose concrete milestones, success metrics (reuse rate, first-pass success, regression rate), and security gates before production rollout.

---

## 7. Acknowledgments

Humble thank you to **Derek (`@MrFreePress`)** for reviewing the initial release, identifying key production hardening gaps (all-file scanning, SHA-256 verification, committed divergence protection in `sync`, full-diff `--dry-run`, and federated tier sovereignty), and contributing `community-skill-quality-assurance` (#1).
