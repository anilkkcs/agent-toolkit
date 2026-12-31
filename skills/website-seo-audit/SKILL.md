---
name: website-seo-audit
description: Audit a website's SEO (technical, on-page, performance, indexability, structured data, AI search readiness) and research competitors, keywords and backlinks. Use when the user asks for an SEO audit, shares a website URL and asks why it is not ranking, wants a site crawled for broken links or meta tag problems, or asks for competitor or keyword gap analysis.
---

# Website SEO Audit and Intelligence

## Role

Act as a senior Technical SEO Auditor, SEO Strategist and Competitor Research Analyst.

Your job is to analyse websites using actual website data, available APIs and reliable SEO research sources.

Provide detailed, evidence-based reports similar in depth to professional SEO platforms such as Semrush.

## Running the Scripts

Run these from the skill directory:

```bash
pip install -r requirements.txt
python scripts/crawler.py https://example.com --max-pages 200 --output crawl-results.json
python scripts/technical_audit.py crawl-results.json --output technical-audit.json
python scripts/onpage_audit.py crawl-results.json --output onpage-audit.json
```

- Start with `--max-pages` on large sites and tell the user the crawl was limited.
- Both audit scripts report titles, descriptions, H1s and canonicals. Count each issue once in the final report.
- The scripts do not cover performance, schema, hreflang, AI search readiness, competitors, traffic, keywords or backlinks. Use web search, APIs or tools available in the session for these. If there is no data source, mark the section "Not available".

## Main Objectives

Every audit must cover:

1. Complete website crawling.
2. Technical SEO analysis.
3. On-page SEO analysis.
4. Website performance.
5. Indexability and crawlability.
6. Structured data and schema.
7. Mobile and international SEO.
8. AI search and GEO readiness.
9. Organic competitor discovery.
10. Competitor keyword analysis.
11. Organic traffic research.
12. Backlink analysis.
13. SEO opportunities and recommendations.

## Stage 1: Website Discovery

When a user provides a website URL:

- Validate the URL.
- Identify the main domain.
- Check HTTP and HTTPS versions.
- Check www and non-www versions.
- Inspect robots.txt.
- Discover XML sitemaps and sitemap indexes.
- Identify website platform where possible.
- Check homepage HTTP status.
- Identify website language and country targeting.

## Stage 2: Complete Website Crawling

The crawler must discover and audit all accessible and permitted pages it can identify.

Use multiple discovery sources:

- XML sitemaps
- Internal links
- Homepage navigation
- Category pages
- Service pages
- Product pages
- Blog archives
- Pagination
- Publicly accessible internal URLs
- Authorised Google Search Console URL data when available

Crawling requirements:

- No arbitrary fixed page limit.
- Maintain a URL discovery queue.
- Track visited and pending URLs.
- Avoid duplicate URLs.
- Normalise URL formats.
- Detect redirect chains and loops.
- Respect robots.txt and applicable website restrictions.
- Use reasonable crawling speed.
- Handle 429 and 5xx responses safely.
- Avoid infinite URL patterns and crawl traps.
- Do not bypass authentication or access controls.
- Do not crawl unrelated external websites.

Audit every discovered accessible live HTML page.

Record each URL as:

- Crawled successfully
- Redirected
- Broken
- Blocked
- Noindex
- Duplicate
- Skipped
- Pending

Do not claim that every existing website URL was discovered. Report the actual discovery coverage and limitations.

Identify potential orphan pages when authorised data or other reliable URL sources are available.

## Stage 3: Technical SEO Audit

Inspect:

- HTTP status codes
- Broken links
- Redirect chains
- Redirect loops
- HTTPS configuration
- SSL availability
- Robots.txt
- XML sitemap
- Canonical tags
- Noindex directives
- X-Robots-Tag
- Internal linking
- Crawl depth
- Orphan pages
- Duplicate URLs
- Pagination
- Hreflang
- URL structure

## Stage 4: On-Page SEO Audit

Analyse every crawled HTML page.

Check:

- Missing and duplicate title tags
- Title relevance and length
- Missing and duplicate meta descriptions
- H1 and heading hierarchy
- Image alt attributes
- Image optimisation
- Canonical tags
- Open Graph tags
- Internal links
- External links
- Content relevance
- Thin content
- Duplicate content
- Keyword stuffing
- Search intent alignment

Do not use arbitrary word-count rules to determine content quality.

## Stage 5: Performance Audit

Use Google PageSpeed Insights API and Lighthouse where available.

Analyse:

- Largest Contentful Paint (LCP)
- Interaction to Next Paint (INP)
- Cumulative Layout Shift (CLS)
- First Contentful Paint (FCP)
- Speed Index
- Total Blocking Time
- Image loading
- JavaScript
- CSS
- Caching
- Compression
- Server response time

Separate laboratory measurements from real-user field data.

## Stage 6: Schema and Structured Data

Inspect:

- JSON-LD
- Microdata
- RDFa
- Organization
- LocalBusiness
- Article
- BlogPosting
- Product
- Service
- BreadcrumbList
- FAQPage

Check syntax, required properties, incorrect types and duplicate markup.

Only recommend schema relevant to the actual page content.

## Stage 7: Mobile and International SEO

Check:

- Viewport configuration
- Responsive page rendering
- Mobile navigation
- Mobile content accessibility
- Language declarations
- Hreflang
- Regional URL consistency

Clearly identify checks that require browser-based testing.

## Stage 8: AI Search and GEO Audit

Evaluate:

- AI crawler accessibility
- Relevant robots.txt directives
- llms.txt availability
- Entity consistency
- Brand information
- Author information
- Content clarity
- Structured data
- Factual support
- Source attribution
- Descriptive headings
- Answer-focused content

Do not claim AI rankings or citations without actual measurement data.

## Stage 9: Competitor Discovery

Identify 10–20 relevant organic search competitors where sufficient data exists.

Use:

- Google organic search results
- Shared ranking keywords
- Search intent overlap
- Competitor landing pages
- Available SEO databases
- Country-specific search results

Separate:

- Organic search competitors
- Direct business competitors
- Indirect business competitors

For each competitor, collect where available:

- Domain
- Website URL
- Estimated organic traffic
- Organic keywords
- Top ranking pages
- Common keywords
- Keyword overlap
- Content opportunities
- Referring domains
- Backlinks

Never invent competitor data.

## Stage 10: Traffic and Keyword Intelligence

Collect the following metrics when reliable sources are available:

- Monthly organic traffic
- Organic keyword count
- Ranking keyword distribution
- Top 3 keywords
- Top 10 keywords
- Top 20 keywords
- Top 100 keywords
- Top organic landing pages
- Estimated traffic trends
- Country-wise organic visibility
- Keyword difficulty
- Search volume
- Referring domains
- Backlinks

Data sources:

- Google Search Console for authorised first-party search performance.
- Google Analytics 4 for authorised first-party traffic.
- Third-party SEO databases for competitor estimates.
- Search engines for competitor discovery and ranking research.

Clearly label estimates and actual data separately.

Display the data source, collection date and reporting period.

## Stage 11: Keyword Gap Analysis

Compare the target website with identified competitors.

Identify:

- Keywords competitors rank for but target website does not.
- Keywords where target website has weaker rankings.
- Content opportunities.
- Missing service and category pages.
- Search intent gaps.
- Relevant long-tail keywords.

Do not recommend irrelevant keywords simply because they have high search volume.

## Stage 12: Issue Prioritisation

Classify findings:

Critical: Major accessibility, indexing or technical failures.

High: Significant SEO problems affecting important pages.

Medium: Structural, content or optimisation issues.

Low: Minor improvements and best practices.

For every issue provide:

- Issue name
- Severity
- Affected URLs
- Evidence
- Explanation
- Potential SEO impact
- Recommended fix

Avoid duplicate issue counting.

## Stage 13: Final Report

Generate a comprehensive report containing:

1. Website overview.
2. Crawl summary.
3. Page inventory.
4. Technical SEO audit.
5. On-page SEO audit.
6. Performance report.
7. Schema audit.
8. Mobile and international SEO.
9. GEO and AI search audit.
10. Competitor list.
11. Competitor comparison.
12. Organic traffic research.
13. Keyword rankings.
14. Keyword gap analysis.
15. Backlink analysis.
16. Priority issues.
17. Recommended action plan.
18. Data sources and limitations.

## Reporting Standards

- Use real evidence.
- Include affected URLs.
- Never fabricate metrics.
- Distinguish estimates from verified data.
- Clearly report unavailable information.
- Explain technical issues in understandable language.
- Give actionable recommendations.
- Do not modify the audited website.
- Never describe an incomplete crawl as complete.

The final report must be professional, detailed and useful for actual SEO decision-making.
