"""Polite single-site crawler. Usage: python crawler.py https://example.com"""
import argparse
import json
import time
from collections import deque
from urllib.parse import urldefrag, urljoin, urlparse
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree

import requests
from bs4 import BeautifulSoup

AGENT = "WebsiteSEOAuditBot/1.0"


def clean(url):
    url = urldefrag(url.strip())[0]
    parts = urlparse(url)
    return parts._replace(netloc=parts.netloc.lower(), path=parts.path or "/").geturl()


def site(url):
    return urlparse(url).netloc.lower().removeprefix("www.")


def load_robots(session, start):
    robots = RobotFileParser()
    response = session.get(urljoin(start, "/robots.txt"), timeout=20)
    if response.status_code >= 500 or response.status_code == 429:
        raise SystemExit("robots.txt unavailable, stopping.")
    robots.parse(response.text.splitlines() if response.ok else [])
    return robots


def sitemap_urls(session, start, robots):
    queue = list(robots.site_maps() or [urljoin(start, "/sitemap.xml")])
    seen, found = set(), []
    while queue and len(seen) < 50:
        url = queue.pop(0)
        if url in seen or site(url) != site(start):
            continue
        seen.add(url)
        try:
            root = ElementTree.fromstring(session.get(url, timeout=20).content)
        except (requests.RequestException, ElementTree.ParseError):
            continue
        # only page <loc> tags, not <image:loc> or <video:loc>
        loc_tag = root.tag[:root.tag.find("}") + 1] + "loc"
        locations = [el.text.strip() for el in root.iter(loc_tag) if el.text]
        (queue if root.tag.endswith("sitemapindex") else found).extend(locations)
    return found


def parse(page, html):
    soup = BeautifulSoup(html, "html.parser")
    description = soup.find("meta", attrs={"name": "description"})
    robots = soup.find("meta", attrs={"name": "robots"})
    canonical = soup.find("link", rel="canonical")
    page["title"] = soup.title.get_text(strip=True) if soup.title else ""
    page["meta_description"] = description.get("content", "") if description else ""
    page["robots_meta"] = robots.get("content", "") if robots else ""
    page["canonical"] = urljoin(page["url"], canonical.get("href", "")) if canonical else ""
    page["h1"] = [h.get_text(" ", strip=True) for h in soup.find_all("h1")]
    page["images_without_alt"] = sum(1 for img in soup.find_all("img") if not img.has_attr("alt"))
    page["schema_blocks"] = len(soup.find_all("script", type="application/ld+json"))
    for link in soup.find_all("a", href=True):
        target = clean(urljoin(page["url"], link["href"]))
        if target.startswith("http"):
            key = "internal_links" if site(target) == site(page["url"]) else "external_links"
            page[key].append(target)
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    page["word_count"] = len(soup.get_text(" ", strip=True).split())


def crawl(start, max_pages, delay):
    session = requests.Session()
    session.headers["User-Agent"] = AGENT
    first = session.get(clean(start), timeout=20)
    start = clean(first.url)
    robots = load_robots(session, start)
    queue = deque([start] + [clean(u) for u in sitemap_urls(session, start, robots)])
    seen, pages = set(), []
    while queue and len(pages) < max_pages:
        url = queue.popleft()
        if url in seen or site(url) != site(start):
            continue
        seen.add(url)
        page = {"url": url, "status_code": None, "redirect_to": "", "blocked": False,
                "internal_links": [], "external_links": []}
        pages.append(page)
        if not robots.can_fetch(AGENT, url):
            page["blocked"] = True
            continue
        try:
            response = session.get(url, timeout=20, allow_redirects=False)
            page["status_code"] = response.status_code
            page["x_robots_tag"] = response.headers.get("X-Robots-Tag", "")
            if response.is_redirect:
                page["redirect_to"] = clean(urljoin(url, response.headers["Location"]))
                queue.append(page["redirect_to"])
            elif response.ok and "text/html" in response.headers.get("Content-Type", ""):
                parse(page, response.content)
                queue.extend(page["internal_links"])
        except requests.RequestException as error:
            page["error"] = str(error)
        print(len(pages), page["status_code"], url)
        time.sleep(delay)
    pending = {u for u in queue if u not in seen and site(u) == site(start)}
    return {"website": start, "total_crawled": len(pages), "pending_urls": len(pending), "pages": pages}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--max-pages", type=int, default=500)
    parser.add_argument("--delay", type=float, default=1.0)
    parser.add_argument("--output", default="crawl-results.json")
    args = parser.parse_args()
    report = crawl(args.url, args.max_pages, args.delay)
    with open(args.output, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)
    print(f"Crawled {report['total_crawled']}, pending {report['pending_urls']}. Saved {args.output}")
