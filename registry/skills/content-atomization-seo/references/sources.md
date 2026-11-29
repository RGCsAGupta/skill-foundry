# Primary Sources & Reference Templates — `content-atomization-seo`

Retrieved: `2026-11-29`

## 1. Primary Specifications & Guidelines

1. **Google Search Central — Article Structured Data (`Article`, `BlogPosting`, `NewsArticle`)**
   - URL: https://developers.google.com/search/docs/appearance/structured-data/article
   - Key specs: Use JSON-LD matching visible page content. Recommended properties: `headline` (matching `<h1>`), `image` (URL or `ImageObject`, `>= 50,000` total pixels across `16:9`, `4:3`, and `1:1` aspect ratios), `datePublished` & `dateModified` (ISO 8601 with timezone), `author` (`Person`/`Organization` with clean `name` without honorifics or `"by "` prefix, plus `url`), and `publisher` (`Organization` with `logo`).

2. **Google Search Central — Canonical URLs (`rel="canonical"`)**
   - URL: https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls
   - Key specs: Always emit an absolute URL (`https://...`) in `<link rel="canonical" href="..." />` (or `Link` HTTP header for non-HTML) to prevent staging/mirror domains from inheriting relative targets. Strip UTM query parameters from canonical URLs.

3. **Google Search Central & Sitemaps Protocol (`sitemap.xml`)**
   - URLs:
     - https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
     - https://www.sitemaps.org/protocol.html
   - Key specs: UTF-8 XML (`http://www.sitemaps.org/schemas/sitemap/0.9`). Hard limits per file: `<= 50,000` URLs and `<= 50 MB` uncompressed (use `<sitemapindex>` if exceeded). `<lastmod>` uses W3C Datetime (`YYYY-MM-DD` or `YYYY-MM-DDThh:mm:ss+00:00`) and must reflect true substantive edits only.

4. **Open Graph Protocol (`ogp.me`)**
   - URL: https://ogp.me/
   - Key specs: Four mandatory `<meta property="og:*" />` tags: `og:title`, `og:type` (use `article` for essays/releases), `og:image` (absolute HTTPS URL), `og:url` (canonical URL). Optional article metadata: `og:description`, `article:published_time`, `article:modified_time`, `article:author`.

5. **RSS 2.0 Specification (RSS Advisory Board)**
   - URL: https://www.rssboard.org/rss-specification
   - Key specs: `<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">`. Required `<channel>` children: `<title>`, `<link>`, `<description>`. Include `<atom:link href="..." rel="self" type="application/rss+xml" />`. Item dates (`<pubDate>`, `<lastBuildDate>`) must follow RFC 822 (`Sun, 29 Nov 2026 12:00:00 GMT` or `+0000`). Include `<guid isPermaLink="true">` with canonical URL.

6. **Google Analytics Campaign UTM Parameters**
   - URLs:
     - https://support.google.com/analytics/answer/10917952
     - https://ga-dev-tools.google/campaign-url-builder/
   - Key specs: Core tags: `utm_source`, `utm_medium`, `utm_campaign`; optional: `utm_content`, `utm_term`, `utm_id`. Keep values lowercase, URL-safe, and consistent. Never attach UTM tags to internal site navigation links or `<link rel="canonical">`.

7. **Meta Instagram Platform — Content Publishing API**
   - URLs:
     - https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/content-publishing
     - https://developers.facebook.com/docs/instagram-platform/content-publishing
   - Key specs: Feed/carousel images must be **JPEG**, **sRGB** color space, `<= 8 MB` per image, aspect ratio between `4:5` (`0.8`) and `1.91:1` (`1080x1350` is optimal `4:5` portrait). Carousels lock aspect ratio to the **first item** and support up to **10** items via the Content Publishing API. Reels cover photos use `9:16` (`1080x1920`). Feed captions truncate around ~125 characters before "... more".

8. **YouTube Help — YouTube Shorts Specifications**
   - URL: https://support.google.com/youtube/answer/10059070
   - Key specs: Standard vertical `9:16` aspect ratio (`1080x1920` max 1080p upload), duration up to 3 minutes (180s) for vertical/square Shorts.

9. **X Developer Platform — Counting Characters**
   - URL: https://docs.x.com/fundamentals/counting-characters
   - Key specs: Standard post limit is **280 weighted characters**. Any recognized URL is wrapped via `t.co` and counts as a flat **23 characters** regardless of UTM length. Emojis and CJK characters carry weight **2**; ASCII/Latin text carries weight **1**.

10. **Hacker News Show HN & Reddit Anti-Spam Policies**
    - URLs:
      - https://news.ycombinator.com/showhn.html
      - https://support.reddithelp.com/hc/en-us/articles/360043504051-What-constitutes-spam-Am-I-a-spammer
    - Key specs:
      - HN: Title must begin with `Show HN:`, describe plainly what was built, link directly to working product/technical artifact, and avoid hype, superlatives, and exclamation points.
      - Reddit: Prohibited actions include automated/bot mass-posting, link-masking, and vote coordination. Follow subreddit rules, disclose affiliation transparently, and keep self-promotion <= ~10% of participation.

---

## 2. Canonical Static HTML + JSON-LD Template

```html
<!doctype html>
<html lang="en" prefix="og: https://ogp.me/ns#">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Exact Article Headline | Site Name</title>
  <meta name="description" content="140-160 char factual summary of the release or essay." />
  <link rel="canonical" href="https://example.com/posts/article-slug" />
  <link rel="alternate" type="application/rss+xml" title="Site Name RSS" href="https://example.com/rss.xml" />

  <!-- Open Graph -->
  <meta property="og:title" content="Exact Article Headline" />
  <meta property="og:type" content="article" />
  <meta property="og:url" content="https://example.com/posts/article-slug" />
  <meta property="og:image" content="https://example.com/assets/article-slug-og-1200x630.jpg" />
  <meta property="og:description" content="140-160 char factual summary of the release or essay." />
  <meta property="article:published_time" content="2026-11-29T12:00:00Z" />
  <meta property="article:modified_time" content="2026-11-29T12:00:00Z" />

  <!-- JSON-LD Article -->
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": "Exact Article Headline",
    "image": [
      "https://example.com/assets/article-slug-16x9.jpg",
      "https://example.com/assets/article-slug-4x3.jpg",
      "https://example.com/assets/article-slug-1x1.jpg"
    ],
    "datePublished": "2026-11-29T12:00:00Z",
    "dateModified": "2026-11-29T12:00:00Z",
    "author": [{
      "@type": "Person",
      "name": "Author Name",
      "url": "https://example.com/about"
    }],
    "publisher": {
      "@type": "Organization",
      "name": "Site Name",
      "logo": {
        "@type": "ImageObject",
        "url": "https://example.com/assets/logo.png"
      }
    }
  }
  </script>
</head>
```

---

## 3. `sitemap.xml` & `rss.xml` Minimal Templates

```xml
<!-- sitemap.xml -->
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://example.com/posts/article-slug</loc>
    <lastmod>2026-11-29T12:00:00+00:00</lastmod>
  </url>
</urlset>
```

```xml
<!-- rss.xml -->
<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Site Name</title>
    <link>https://example.com/</link>
    <description>Engineering notes and product releases.</description>
    <atom:link href="https://example.com/rss.xml" rel="self" type="application/rss+xml" />
    <item>
      <title>Exact Article Headline</title>
      <link>https://example.com/posts/article-slug</link>
      <guid isPermaLink="true">https://example.com/posts/article-slug</guid>
      <pubDate>Sun, 29 Nov 2026 12:00:00 GMT</pubDate>
      <description><![CDATA[Concise factual summary of the release or essay.]]></description>
    </item>
  </channel>
</rss>
```

---

## 4. Instagram Carousel JPEG Verification Script (Pillow)

```python
from pathlib import Path
from PIL import Image

slides = sorted(Path("dist/ig-carousel").glob("slide-*.jpg"))
assert 2 <= len(slides) <= 10, f"Expected 2-10 slides, got {len(slides)}"
for p in slides:
    assert p.stat().st_size <= 8 * 1024 * 1024, f"{p.name} exceeds 8 MB"
    with Image.open(p) as im:
        assert im.format == "JPEG", f"{p.name} must be JPEG, got {im.format}"
        assert im.mode == "RGB", f"{p.name} must be RGB/sRGB, got {im.mode}"
        assert im.size == (1080, 1350), f"{p.name} must be 1080x1350, got {im.size}"
```
