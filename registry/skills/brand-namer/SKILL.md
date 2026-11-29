---
name: brand-namer
description: >-
  Guides professional brand, product, company, and domain naming research using
  INTA mark-strength classification, Nice trademark classes, systematic candidate
  generation, ICANN RDAP/WHOIS domain verification, USPTO/WIPO trademark
  screening, multilingual safety checks, and weighted scoring. Use when naming a
  company, product, feature, or rebrand. Do not use for formal legal trademark
  filings, marketing taglines, or product positioning (use gtm-positioning-brief).
license: MIT
metadata:
  author: VAMFI
  version: "2.0.0"
  tags: [branding, naming, domains, rdap, whois, trademarks, marketing, strategy]
---

# Brand & Product Naming SOP

Produce distinctive, pronounceable, linguistically safe, and legally/domain-verified name finalists—never unscreened brainstorm lists or "no DNS = available" guesses.

Read [references/naming-methodology.md](./references/naming-methodology.md) for INTA classifications, phonosemantics, and Nice classes; cite [references/sources.md](./references/sources.md) for official domain and trademark registries.

## Ordered Workflow

### Phase 1 — Strategic Foundation & Territories
1. **Extract brief & constraints:** Product function, target buyer, desired personality, syllable/length targets, required TLDs (e.g., `.com` vs. `.io`/`.ai`), target markets/languages, and relevant **Nice Classification** classes (e.g., Class 9 software/hardware, Class 35 analytics, Class 42 SaaS). Ask concise clarifying questions if critical constraints are missing.
2. **Map competitive naming whitespace:** Research 10–20 competitors, classify each on the **INTA Mark Strength Spectrum** (`Generic -> Descriptive -> Suggestive -> Arbitrary -> Fanciful/Coined`), and list overused tropes to avoid.
3. **Define 3–5 conceptual territories:** Frame abstract, metaphorical, suggestive, or coined territories (reject descriptive or generic concepts) and align with the user before mass generation.

### Phase 2 — High-Volume Generation & Etymology
Generate **200+ candidates** (aim higher for crowded `.com` markets) across approved territories using morpheme mining, sound symbolism, CV/CVC matrices, cross-language roots, surgical blends, and phonetic respellings. Record exact etymology/construction for every surviving name.

### Phase 3 — Fast Hygiene & Domain Screening (RDAP / WHOIS Required)
Filter candidates cheaply before deep screening:
1. **Pronunciation & Phone-Spelling Gate:** Single obvious pronunciation, ideally 1–3 syllables (`<= 12` chars), passes "spell it over the phone without C-vs-K ambiguity."
2. **INTA Gate:** Reject Generic and Descriptive names; target **Suggestive, Arbitrary, or Fanciful/Coined**.
3. **RDAP / WHOIS Domain Verification:** Run the bundled checker on top candidates:
   ```bash
   ./scripts/check-domains.sh <candidate> "com io co ai app dev org"
   ```
   **Never equate "no DNS records" with availability.** Many registered domains are parked with empty DNS; trust only ICANN RDAP (`404 Not Found` / unregistered) or authoritative WHOIS (`No match` / `Domain not found`).

### Phase 4 — Deep Screening (Finalists Only)
Run all five checks on every surviving candidate:
1. **Company & Phonetic Conflict Check:** Web-search `"<name>"` across industries for identical or sound-alike brands; rate conflict `NONE / LOW / MEDIUM / HIGH / BLOCKING`.
2. **Trademark Pre-Screen:** Search relevant **Nice classes** in **USPTO Trademark Search**, **WIPO Global Brand Database**, and target regional registries (EUIPO TMview / CIPO). Flag exact and phonetic sound-alike conflicts; note clearly that automated screening is not legal advice.
3. **Multilingual & Pharma Safety:** Check meanings, slang, profanity, and pharmaceutical sound-alikes across at least 5+ target languages (e.g., English, Spanish, French, German, Portuguese, Japanese, Mandarin, Hindi, Arabic).
4. **Social Handles:** Check `@<name>` on GitHub (`api.github.com/users/<name>`), X, Instagram, LinkedIn, and Reddit (`AVAILABLE` vs. `TAKEN (active/inactive)`).

### Phase 5 — Weighted Scorecard & Honest Report
Score 3–5 finalists (`1–10`) using weights: Memorability `20%`, Pronounceability `15%`, Domain `15%`, Trademark clearance `15%`, Spellability `10%`, Emotional resonance `10%`, Differentiation `10%`, Scalability `5%`.
Present each finalist with: pronunciation guide, etymology, INTA tier, RDAP/WHOIS domain table, handle status, trademark/conflict summary, linguistic table, prominent **Red Flags**, weighted score, and a candid recommendation.

## Verification Gate & Failure Modes

- **Avoid:** Calling a parked domain "available" from `dig`/DNS alone; pitching descriptive names (`TempMonitorPro`); hiding trademark or foreign-language red flags; presenting only 1 option.
- **Gate before completion:**
  - [ ] Every finalist's domain status is verified via RDAP or WHOIS (never DNS alone).
  - [ ] INTA strength tier, Nice class relevance, company conflicts, and 5+ language checks are documented.
  - [ ] `3–5` finalists are presented with etymology, weighted scorecards, and prominent red flags.
