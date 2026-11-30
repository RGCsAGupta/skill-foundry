---
name: seo-aeo-geo-web
description: >-
  Structure websites, OSS hubs, and cross-linked personal and organization
  portfolios for Search (SEO), Answer Engines (AEO), and Generative Engines
  (GEO) using Schema.org @graph entity linking, answer-first blocks, llms.txt,
  and AI crawler policies. Use when publishing landing pages, engineering
  blogs, or cross-domain portfolio links. Do not use for social image/video
  production or multi-channel distribution (use content-atomization-seo).
license: MIT
metadata:
  author: VAMFI
  version: "1.0.0"
  tags: [seo, aeo, geo, schema-org, json-ld, llms-txt, structured-data, web]
---

# SEO, AEO & GEO Entity Architecture

Make pages legible to search crawlers, voice/featured-snippet extractors, and LLM answer engines through unambiguous linked entities, concise answers, and machine-readable indexes.

## Workflow (Execute in Order)

### 1. Build a Linked JSON-LD `@graph` (Not Isolated Snippets)
Connect every core entity on the page inside one `<script type="application/ld+json">` `@graph` using canonical `@id` URIs so crawlers resolve authorship and ownership unambiguously across domains:
- **`Organization`** (`https://org.example/#organization`): `name`, `url`, `logo`, `founder: {"@id": "...#person"}`, `sameAs` (GitHub org, social/Wikidata profiles, flagship portal).
- **`Person`** (`https://person.example/#person`): `name`, `url`, `jobTitle`, `worksFor: {"@id": "...#organization"}`, `sameAs` (GitHub, LinkedIn, org domain).
- **`SoftwareSourceCode` / `SoftwareApplication`**: `name`, `codeRepository`, `license`, `programmingLanguage`, `author`/`publisher` pointing to `@id` of `Organization` or `Person`, `url`.
- **`BlogPosting` / `TechArticle`**: `headline`, `description`, `datePublished`, `dateModified`, `author` -> `Person @id`, `publisher` -> `Organization @id`, `about` -> `SoftwareSourceCode @id`, `mainEntityOfPage`.
- **`BreadcrumbList`** matching visible UI navigation and **`FAQPage`** strictly matching visible on-page Q&A text (never hide FAQ schema that is absent from rendered copy).

### 2. Cross-Link Personal Blog & Organization Pages Bidirectionally
- Put contextual links with descriptive anchor text (never `"click here"`) in three places:
  1. Hero / primary navigation (`Person` site <-> `Organization` product page).
  2. Writing / Case Study sections (`BlogPosting` essay explains *why*; `Organization` product page hosts live tools, docs, and downloads).
  3. About / Footer bio (`Person` linked as founder of `Organization`, `Organization` linked as publisher/maintainer).
- Mirror those exact canonical URLs in `sameAs` and `@graph` references.

### 3. Write for AEO & GEO Extraction
- Place an **Answer-First TL;DR** near the top (1–3 plain sentences + crisp bullet facts stating who built it, license, what problem it solves, and where to install/verify).
- Put real metrics, dates, commands, and primary sources in clean prose and semantic `<table>` / `<dl>` / `<details>` Q&A blocks—avoid burying core specs only inside screenshots or collapsed tabs.
- Include full `<link rel="canonical">`, Open Graph (`og:site_name`, `og:title`, `og:description`, `og:url`, `og:image`, `og:type`), and Twitter Card (`twitter:card`, `twitter:title`, `twitter:description`, `twitter:image`) metadata.

### 4. Publish Curated `/llms.txt`, `robots.txt` & `sitemap.xml`
- **`/llms.txt` (`< 10 KB`):** Follow the strict order—exact one `# Title`, immediate `> Summary blockquote`, short orientation paragraphs, then `## Section` headers with `- [Link Title](https://...): One-line description` across 10–50 highest-signal URLs (including sister-site `/llms.txt` cross-links). Do not dump entire low-value archives.
- **`/robots.txt`:** Explicitly allow or govern search and AI retrieval crawlers (`*`, `OAI-SearchBot`, `GPTBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`, `Applebot-Extended`) as intended by the publisher, and declare `Sitemap: https://domain.example/sitemap.xml`.
- **`/sitemap.xml`:** Include every canonical indexable URL with accurate ISO `lastmod` (`YYYY-MM-DD`).

## Verification Gate

- [ ] Every `<script type="application/ld+json">` parses cleanly with zero JSON errors and contains zero broken/orphan `@id` references.
- [ ] Visible page copy, `FAQPage` questions, `<link rel="canonical">`, `og:url`, and `sitemap.xml` URLs match exactly.
- [ ] `/llms.txt` is valid Markdown starting with a single `#` H1 + `>` blockquote and stays under `10 KB`.
- [ ] Bidirectional anchor links + `sameAs` connect the personal site, organization site, and source repository cleanly.
