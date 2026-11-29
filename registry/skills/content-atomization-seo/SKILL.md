---
name: content-atomization-seo
description: Turn a single engineering/product release or long-form essay into canonical SEO-optimized static HTML (Open Graph tags, JSON-LD Article schema, absolute canonical link, XML sitemap, RSS 2.0 feed, UTM taxonomy) plus platform-native distribution derivatives (Instagram 4:5 1080x1350 RGB JPEG carousels, 9:16 Reels/YouTube Shorts storyboards, LinkedIn & X threads <= 280 chars, and human-posted anti-spam HN/Reddit briefs). Use when packaging a finished essay, changelog, or launch post for search indexing and multi-channel distribution. Do not use for paid ad media buying, core product positioning (gtm-positioning-brief), or automated bot posting.
license: MIT
metadata:
  version: "1.0.0"
  tags: [seo, open-graph, json-ld, sitemap, rss, utm, instagram, reels, shorts, social-distribution]
---

# Content Atomization & Canonical SEO Pipeline

Transform one canonical essay or product release into search-indexed static web artifacts and platform-native distribution assets without duplicate-content drift, broken media specs, or spam penalties. See `references/sources.md` for templates and primary-source specifications.

## 1. Extract the Canonical Core & UTM Matrix

1. **Freeze One Source of Truth**:
   - Define the exact canonical `https://` URL (no trailing/query-param drift), `<h1>` headline, `140-160` char meta description, ISO 8601 `datePublished` / `dateModified`, clean author `name` (no honorifics or `"by "` prefix), and 3-5 verifiable core claims/metrics from the source text.
2. **Build the Outbound UTM Matrix**:
   - Use lowercase snake/kebab-case parameters on **outbound distribution links only** (`utm_source`, `utm_medium`, `utm_campaign=<slug>`, optional `utm_content=<variant>`):
     - `x` / `social` | `linkedin` / `social` | `instagram` / `social` | `youtube_shorts` / `video` | `newsletter` / `email`
   - Never append UTM parameters to internal site links, `rss.xml` `<link>`, `sitemap.xml` `<loc>`, `<link rel="canonical">`, or `og:url`.

## 2. Emit Canonical Static HTML, Sitemap & RSS 2.0

1. **Static HTML `<head>` (`ogp.me` + Canonical + JSON-LD)**:
   - Include `<link rel="canonical" href="https://...">` with an **absolute** HTTPS URL and `<link rel="alternate" type="application/rss+xml" ...>`.
   - Emit the 4 required Open Graph tags (`og:title`, `og:type="article"`, `og:image`, `og:url`) plus `og:description`, `article:published_time`, and `article:modified_time`.
   - Embed JSON-LD `@type: "Article"` (or `BlogPosting` / `NewsArticle`) matching visible page copy: `headline`, `datePublished`, `dateModified`, `author` (`Person`/`Organization`), `publisher` (`Organization` + `logo`), and `image` array (`16:9`, `4:3`, `1:1`, each `>= 50,000` total pixels).
2. **`sitemap.xml` (`sitemaps.org`)**:
   - List canonical `<loc>` entries only (`<= 50,000` URLs and `<= 50 MB` uncompressed per file; split with `<sitemapindex>` if larger).
   - Set `<lastmod>` (W3C Datetime) strictly to substantive content/schema updates; never bulk-stamp all URLs with build time.
3. **`rss.xml` (RSS 2.0)**:
   - Include required `<channel>` elements (`<title>`, `<link>`, `<description>`) plus `<atom:link rel="self" type="application/rss+xml" />`.
   - Each `<item>` must use canonical `<link>`, `<guid isPermaLink="true">`, and RFC 822 `<pubDate>` (e.g., `Sun, 29 Nov 2026 12:00:00 GMT`).

## 3. Generate Platform-Native Distribution Derivatives

1. **Instagram 4:5 Carousel (`1080x1350` RGB JPEG)**:
   - Export **JPEG only** (no PNG/WebP), **sRGB/RGB** color mode (never CMYK/RGBA), `<= 8 MB` per slide, **max 10 slides** (API Content Publishing limit), all locked to `1080x1350` (`4:5`) matching slide 1.
   - Slide 1 carries a bold single-idea hook (`<= 8` words); reserve safe margins (`>= 90px` top/bottom/sides) for UI chrome; end on a clear takeaway + CTA.
   - Front-load the caption hook in the **first 125 characters** before feed truncation (`"... more"`); note link-in-bio/comment because Instagram feed captions do not hyperlink URLs.
2. **9:16 Reels / YouTube Shorts Storyboard (`1080x1920`)**:
   - Script 4-6 timed beats (`0-3s` visual/spoken hook, `3-20s` core mechanism/demo, `20-45s` proof/benchmark, final `5s` CTA), keeping total runtime `<= 60s` for high retention (hard Shorts vertical cap: `180s`).
   - Specify on-screen burned-in captions inside the center safe zone (avoid bottom 20% description overlay and right-edge action icons).
3. **LinkedIn & X/Twitter Threads**:
   - **X Thread**: Each post `<= 280` **weighted** characters (every URL counts as `23` chars via `t.co`; emojis/CJK count as `2`). Post 1 = concrete claim + `1/` marker (no link); attach UTM link + takeaway in the final post.
   - **LinkedIn**: Scannable 1-2 sentence paragraphs (`<= 1,300` chars optimal), zero-click insight first, UTM link in final line or first comment.
4. **Anti-Spam HN & Reddit Launch Briefs (Human-Posted Only)**:
   - Draft briefs for **manual human review and posting only**—never generate auto-posting bots, multi-account coordination, or cross-sub blast scripts.
   - **Hacker News (`Show HN`)**: Title starts with `Show HN: <Name> – <Plain factual description>` (zero hype adjectives, superlatives, or `!`). Pair with a brief maker comment explaining architecture, tradeoffs, and limitations.
   - **Reddit**: Tailor per target subreddit, require explicit check of sidebar rules, disclose author/builder affiliation, and preserve a >= 90/10 organic-to-promotional participation ratio.

## 4. Verification Gate

Run all checks on generated outputs before declaring completion:
- [ ] **HTML / JSON-LD / OGP Check**: Confirm `<link rel="canonical">` is absolute HTTPS with zero UTM params, all 4 `og:*` tags exist, and JSON-LD parses cleanly (`python3 -m json.tool` on extracted `<script type="application/ld+json">`) with matching `headline` and ISO 8601 dates.
- [ ] **XML Well-Formedness (`sitemap.xml` & `rss.xml`)**: Parse with `xmllint --noout sitemap.xml rss.xml` (or Python `xml.etree.ElementTree`); verify RSS `<pubDate>` is RFC 822 and sitemap counts stay `<= 50,000` URLs / `<= 50 MB`.
- [ ] **Instagram JPEG Audit**: Verify every slide is `JPEG`, `RGB`, `(1080, 1350)`, `<= 8 MB`, count `<= 10`, and caption hook fits `<= 125` chars (see Pillow snippet in `references/sources.md`).
- [ ] **X Thread Weight Check**: Verify every post is `<= 280` weighted chars counting each URL as `23` chars.
- [ ] **HN / Reddit Compliance Check**: Confirm zero hype buzzwords (`revolutionary`, `game-changing`, `10x`), no exclamation marks in HN title, and explicit human-posting/affiliation notes.

## 5. Failure Modes to Avoid

- **Relative canonical or UTM-polluted `og:url` / `sitemap.xml`**: Splits PageRank across staging domains and tracked variants.
- **Exporting Instagram slides as PNG, RGBA, CMYK, or mixed ratios**: Rejected by Meta Content Publishing API or cropped awkwardly to slide 1's aspect ratio.
- **Burying Instagram caption hook past 125 characters or X links without `t.co` budget**: Truncates hooks behind `"more"` or overflows 280 weighted chars.
- **Marketing hype on HN or unvetted cross-posting on Reddit**: Triggers immediate flagging, moderator removal, or domain-wide spam bans.
