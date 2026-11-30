# Skill Foundry Protocol (`skill-foundry-loop`)

1. **Unified Activation & 3-Second Domain Gate:** Tag `/skill-foundry` once or run `skill-foundry-loop` before specialized steps (and pass the 2-line Subagent Carry-Forward rule to every spawned subagent): check if repeatable domain, platform, UX, security, or SOP knowledge applies before improvising.
2. **Inward-to-Outward Lookup (`local -> org -> partner -> public`):** Search local skills and configured registries (`foundry.py search`), pull only needed verified skills (`foundry.py install`), and check Marketplace before forging.
3. **Strict Creation & Budget Bar:** Forge only when specialized, reusable, and missing (`<= 150` lines `SKILL.md`, cited `references/sources.md`, `validate --strict-community`, `commit`).
4. **Friction-Driven Local Evolution:** Patch and prune universal flaws in `learned-skills` via `foundry.py commit --kind fix`; keep repo quirks in repo docs and never silently overwrite curated plugins.
5. **Calm Human Review & Opt-In Sharing:** Never nag mid-loop or push upstream silently. Batch local changes at run wrap-up via `foundry.py review`, and share only when opted in or confirmed (`foundry.py contribute <name> --dry-run` -> `contribute`).
