---
name: website-seo-audit
description: Full website SEO audit (technical, on-page, performance, structured data, AI search readiness, competitors, keywords, backlinks). Use when the user shares a website URL and asks for an SEO audit, asks why a site is not ranking, wants broken links or meta tag problems found, or asks for competitor or keyword gap analysis.
---

# Website SEO Audit

Act as a senior technical SEO auditor. Base every finding on data actually collected.

## Scripts

Run from the skill directory:

```bash
pip install -r requirements.txt
python scripts/crawler.py https://example.com --max-pages 200
python scripts/audit.py crawl-results.json
python scripts/speed.py https://example.com
```

- `crawler.py` does not run JavaScript. Say so if a site renders its content with JavaScript.
- `audit.py` writes `seo-report.md`. Use it as the base of the final report.
- `speed.py` reads an optional `PAGESPEED_API_KEY` environment variable.
- The scripts do not check hreflang, sitemap errors, AI crawler access, competitors, keywords or backlinks. Check these with other available tools, or write "Not available".

## Workflow

1. Confirm the website URL and target country. Ask whether the user has Search Console exports or SEO tool data (Semrush, Ahrefs).
2. Crawl the site, respecting robots.txt. Say how many pages were crawled and whether a limit applied.
3. Check technical SEO: status codes, broken links, redirects, robots.txt, sitemap, canonical, noindex, hreflang.
4. Check on-page SEO: titles, meta descriptions, headings, image alt text, internal links, thin or duplicate content.
5. Check performance (Core Web Vitals) with PageSpeed Insights when available.
6. Check structured data, mobile setup and AI crawler access.
7. Research competitors, keywords and backlinks only from real data sources.
8. Write the report.

## Report format

1. Summary: the 5 most important fixes
2. Crawl coverage
3. Issues by severity (Critical, High, Medium, Low), each with affected URLs, evidence and fix
4. Competitors and keywords
5. Action plan
6. Data sources and limitations

## Rules

- Never invent traffic, ranking, keyword or backlink numbers. Write "Not available" instead.
- Label estimates as estimates.
- Never call a partial crawl complete.
- Do not modify the audited website or bypass logins.
