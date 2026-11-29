---
name: contribute-skill
description: >-
  Opt-in workflow to sanitize, strictly validate, inspect the full diff, and
  submit a new or improved skill from learned-skills as a Pull Request to a
  configured federated or public registry (VAMFI/skill-foundry).
license: MIT
metadata:
  author: VAMFI
  version: "1.2.0"
  tags: [meta, skill-foundry, community, federation, pull-request]
---

# Contribute Skill (Opt-In)

Share vetted skills and improvements safely via automated PR + CI gates. Never push silently without opt-in or cross tier boundaries without explicit confirmation.

## Workflow

1. **Verify Opt-In Preference & Target Registry:**
   ```bash
   python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py config --show
   python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py registry list
   ```
   - If `opt_in_contribute` is `false` and the user wants sharing enabled:
     `python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py config --opt-in-contribute true`
2. **Strict Portability, PII & Safety Gate:**
   ```bash
   python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py validate ~/.gemini/config/plugins/learned-skills/skills/<skill-name> --strict-community
   ```
   - Strip any private repo names, client identifiers, local paths, emails, or internal hostnames before sharing.
   - Apply the `community-skill-quality-assurance` checklist (review boundary, overlap search, source grounding, and synthetic behavior/permission checks) if installed or via `foundry.py install community-skill-quality-assurance`.
3. **Inspect Full Unified Diff & Warnings (Dry Run Mandatory):**
   ```bash
   python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py contribute <skill-name> --dry-run
   ```
   - Review every line of the unified diff and resolve any `HUMAN REVIEW WARNINGS` flagged by the scanner.
4. **Submit Upstream PR:**
   ```bash
   python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py contribute <skill-name> [--target <registry>] [--confirm]
   ```
   - Skills originating from `org`, `partner`, or `commercial` registries require `--confirm` before promoting outward to a broader tier.

## Failure Modes to Avoid

- Contributing skills with hardcoded user paths, secrets, private IPs, emails, internal hostnames, or proprietary project details.
- Bypassing `--dry-run` full-diff inspection before submission.
