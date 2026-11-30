---
name: oss-readme-and-docs
description: >-
  Write clear, scannable, human-centered GitHub open-source README.md files and
  progressive companion docs (INSTALL.md, guides, RFCs) combining Standard
  Readme, Make a README, and Diataxis principles. Use when creating or rewriting
  an OSS repository README or documentation architecture. Do not use for
  marketing ad copy or internal-only sprint notes.
license: MIT
metadata:
  author: VAMFI
  version: "1.0.0"
  tags: [documentation, readme, open-source, github, diataxis, developer-experience]
---

# Open-Source README & Documentation Craft

Treat `README.md` as a 30-second storefront and routing table—never dump an entire manual into one scrolling wall of text.

## Core Principles

- **Assume zero insider context:** Explain the problem in plain English before naming internal modules or acronyms.
- **Copy-paste ready:** Every install, CLI flag, and smoke-test command in `README.md` must work verbatim against the current release.
- **Diátaxis separation:** Keep *Tutorials* (quick start), *How-to guides* (task recipes), *Reference* (CLI/config tables), and *Explanation* (architecture RFCs/design rationale) clearly separated via progressive links.

## Recommended README Structure (In Order)

1. **Header Storefront (First Viewport):**
   - Project title + optional clean SVG/PNG wordmark + live Shields.io badges (CI build status, current GitHub Release/tag, license, runtime requirements).
   - **One-sentence value proposition** stating what it does, who it is for, and its standout constraint.
   - **Why It Exists (2–4 sentences):** State the concrete pain without fluff, plus links to the live demo/explorer and deep-dive write-up.
2. **Prerequisites & 30-Second Quick Start:**
   - Explicit runtime prerequisites (language version, Git, optional CLI tools).
   - Minimal 3-command clone/install/verify snippet that gets a newcomer to a working check immediately.
3. **Visual Mental Model:**
   - One clean Mermaid flowchart or compact ASCII diagram showing how data/control flows end-to-end.
   - One scannable comparison/support matrix (harnesses, platforms, or tiers).
4. **Core Workflow & Progressive Disclosure:**
   - Briefly cover the main command/workflow with a crisp CLI reference table.
   - Link out cleanly for depth: `INSTALL.md` (agent-readable or manual install), `CONTRIBUTING.md`, `SECURITY.md`, and `docs/` architectural guides or human operator checklists.
5. **Trust, Safety & Roadmap:**
   - Summarize security boundaries, default opt-in/privacy posture, and near-term milestones so contributors see where help fits.
6. **Contributing, Acknowledgments & License:**
   - Exact test command (`unittest`/`pytest`/`npm test`), link to `CONTRIBUTING.md`, credit external contributors with PR links, and state copyright entity + license linking `./LICENSE`.

## Authoring Rules & Failure Modes to Avoid

- **No stale drift:** Sync badges, version numbers, skill/feature counts, and CLI flags with the actual repo whenever cutting a release.
- **No broken relative links:** Verify every `./path` link points to a committed file in the repository.
- **No dead setup commands:** Run quick-start commands or match them directly to tested scripts/CI steps.

## Verification Gate

- [ ] Newcomer passes the 5-second scan: knows what the project does, why it exists, and how to try it in under 30 seconds.
- [ ] Every relative link in `README.md` resolves to an existing file on disk.
- [ ] Version numbers, counts, CLI flags, and badge URLs match the tagged release and CI workflow filename.
