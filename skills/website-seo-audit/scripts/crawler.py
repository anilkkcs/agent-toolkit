
import argparse
import json
import time
import gzip
import hashlib
import logging
import re

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from collections import deque
from urllib.parse import urljoin, urlparse, urlunparse, parse_qsl, urlencode
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree

import requests
from bs4 import BeautifulSoup


USER_AGENT = "WebsiteSEOAuditBot/1.0"
TRACKING_PARAMS = {
    "utm_source", "utm_medium", "utm_campaign",
    "utm_term", "utm_content", "gclid", "fbclid"
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


class WebsiteCrawler:

    def __init__(self, start_url, delay=1.0, max_pages=None):
        self.start_url = self.normalize_url(start_url)
        self.domain = urlparse(self.start_url).netloc.lower()

        self.delay = max(0.5, delay)
        self.max_pages = max_pages

        self.session = requests.Session()
        retry_strategy = Retry(
    total=3,
    connect=3,
    read=3,
    backoff_factor=0.5,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
    respect_retry_after_header=True
)

adapter = HTTPAdapter(max_retries=retry_strategy)

self.session.mount("http://", adapter)
self.session.mount("https://", adapter)
        self.session.headers.update({
            "User-Agent": USER_AGENT
        })

        self.visited = set()
        self.discovered = set()
        self.queue = deque()
        self.results = []

        self.robots = RobotFileParser()
        self.robots_url = urljoin(self.start_url, "/robots.txt")
        self.robots_available = False

    @staticmethod
    def normalize_url(url):
        parsed = urlparse(url.strip())

        scheme = parsed.scheme.lower() or "https"
        hostname = (parsed.hostname or "").lower()

        if not hostname:
            return None

        netloc = hostname

        if parsed.port:
            default_port = (
                scheme == "https" and parsed.port == 443
            ) or (
                scheme == "http" and parsed.port == 80
            )

            if not default_port:
                netloc += f":{parsed.port}"

        path = re.sub(r"/{2,}", "/", parsed.path or "/")

        if path != "/" and path.endswith("/"):
            path = path.rstrip("/")

        query_items = [
            (key, value)
            for key, value in parse_qsl(
                parsed.query, keep_blank_values=True
            )
            if key.lower() not in TRACKING_PARAMS
        ]

        query = urlencode(query_items)

        return urlunparse((
            scheme,
            netloc,
            path,
            "",
            query,
            ""
        ))

    def is_internal(self, url):
        parsed = urlparse(url)
        return parsed.netloc.lower() == self.domain

    def load_robots(self):
        try:
            response = self.session.get(
                self.robots_url,
                timeout=15
            )

            if response.status_code == 200:
                self.robots.parse(response.text.splitlines())
                self.robots_available = True
                logging.info("robots.txt loaded")
            elif response.status_code in (404, 410):
                self.robots.parse([])
                logging.info("No robots.txt found")
            else:
                logging.warning(
                    "robots.txt returned %s. "
                    "Conservative crawling enabled.",
                    response.status_code
                )

        except requests.RequestException as error:
            logging.warning("robots.txt unavailable: %s", error)

    def is_allowed(self, url):
        if not self.robots_available:
            return False

        return self.robots.can_fetch(USER_AGENT, url)

def discover_sitemaps(self):
    sitemap_urls = set()

    if self.robots_available:
        try:
            sitemap_urls.update(
                self.robots.site_maps() or []
            )
        except Exception as error:
            logging.warning(
                "Could not read sitemap declarations: %s",
                error
            )

    sitemap_urls.update({
        urljoin(self.start_url, "/sitemap.xml"),
        urljoin(self.start_url, "/sitemap_index.xml")
    })

    sitemap_queue = list(sitemap_urls)
    processed_sitemaps = set()
    discovered_urls = set()

    while sitemap_queue:
        sitemap_url = sitemap_queue.pop(0)

        if sitemap_url in processed_sitemaps:
            continue

        processed_sitemaps.add(sitemap_url)

        if not self.is_internal(sitemap_url):
            continue

        try:
            response = self.session.get(
                sitemap_url,
                timeout=(10, 30)
            )

            response.raise_for_status()

            content = response.content

            # Handle gzip-compressed sitemaps
            if (
                sitemap_url.lower().endswith(".gz")
                or content.startswith(b"\x1f\x8b")
            ):
                content = gzip.decompress(content)

            root = ElementTree.fromstring(content)

            root_type = root.tag.split("}")[-1].lower()

            if root_type not in ("urlset", "sitemapindex"):
                logging.warning(
                    "Unsupported sitemap format: %s",
                    sitemap_url
                )
                continue

            for element in root:

                element_type = element.tag.split("}")[-1].lower()

                loc_element = next(
                    (
                        child for child in element
                        if child.tag.split("}")[-1].lower() == "loc"
                    ),
                    None
                )

                if loc_element is None:
                    continue

                location = (loc_element.text or "").strip()

                if not location:
                    continue

                location = urljoin(sitemap_url, location)

                if root_type == "sitemapindex":

                    if self.is_internal(location):
                        if location not in processed_sitemaps:
                            sitemap_queue.append(location)

                elif element_type == "url":

                    normalized = self.normalize_url(location)

                    if normalized and self.is_internal(normalized):
                        discovered_urls.add(normalized)

            logging.info(
                "Processed sitemap: %s",
                sitemap_url
            )

        except Exception as error:
            logging.warning(
                "Could not process sitemap %s: %s",
                sitemap_url,
                error
            )

    logging.info(
        "Total sitemap URLs discovered: %s",
        len(discovered_urls)
    )

    return discovered_urls

    def add_url(self, url):
        normalized = self.normalize_url(url)

        if not normalized:
            return

        if not self.is_internal(normalized):
            return

        if normalized not in self.discovered:
            self.discovered.add(normalized)
            self.queue.append(normalized)

    def extract_links(self, soup, current_url):
        links = set()

        for anchor in soup.find_all("a", href=True):
            target = urljoin(
                current_url,
                anchor["href"]
            )

            normalized = self.normalize_url(target)

            if normalized and self.is_internal(normalized):
                links.add(normalized)

        return links

    def crawl_page(self, url):
        result = {
            "url": url,
            "status_code": None,
            "final_url": None,
            "content_type": None,
            "title": None,
            "meta_description": None,
            "h1": [],
            "canonical": None,
            "robots_meta": None,
            "word_count": 0,
            "internal_links": [],
            "external_links": [],
            "html_hash": None,
            "error": None
        }

        if not self.is_allowed(url):
            result["error"] = "Blocked or robots.txt unavailable"
            return result

        try:
            response = self.session.get(
                url,
                timeout=25,
                allow_redirects=True
            )

            result["status_code"] = response.status_code
            result["final_url"] = response.url
            result["content_type"] = response.headers.get(
                "Content-Type", ""
            )

            if response.status_code != 200:
                return result

            if not self.is_internal(response.url):
                result["error"] = "Redirected outside target domain"
                return result

            if "text/html" not in result["content_type"].lower():
                return result

            content = response.text

            result["html_hash"] = hashlib.sha256(
                content.encode("utf-8", errors="replace")
            ).hexdigest()

            soup = BeautifulSoup(content, "html.parser")

            if soup.title:
                result["title"] = soup.title.get_text(
                    " ", strip=True
                )

            description = soup.find(
                "meta", attrs={"name": re.compile(
                    "^description$", re.I
                )}
            )

            if description:
                result["meta_description"] = description.get(
                    "content", ""
                )

            result["h1"] = [
                heading.get_text(" ", strip=True)
                for heading in soup.find_all("h1")
            ]

            canonical = soup.find(
                "link",
                rel=lambda value: value and "canonical" in value
            )

            if canonical:
                result["canonical"] = urljoin(
                    response.url,
                    canonical.get("href", "")
                )

            robots_meta = soup.find(
                "meta",
                attrs={"name": re.compile(
                    "^(robots|googlebot)$", re.I
                )}
            )

            if robots_meta:
                result["robots_meta"] = robots_meta.get(
                    "content", ""
                )

            for element in soup([
                "script", "style", "noscript",
                "svg", "nav", "footer"
            ]):
                element.decompose()

            text = soup.get_text(" ", strip=True)
            result["word_count"] = len(text.split())

            all_links = self.extract_links(
                BeautifulSoup(content, "html.parser"),
                response.url
            )

            result["internal_links"] = sorted(all_links)

            return result

        except requests.RequestException as error:
            result["error"] = str(error)
            return result

    def run(self):
        logging.info("Starting crawl: %s", self.start_url)

        self.load_robots()

        if not self.robots_available:
            raise RuntimeError(
                "Robots.txt could not be verified. "
                "Crawling stopped for safety."
            )

        sitemap_urls = self.discover_sitemaps()

        for url in sitemap_urls:
            self.add_url(url)

        self.add_url(self.start_url)

        while self.queue:

            if (
                self.max_pages is not None
                and len(self.visited) >= self.max_pages
            ):
                logging.warning("Configured page limit reached")
                break

            url = self.queue.popleft()

            if url in self.visited:
                continue

            self.visited.add(url)

            logging.info(
                "Crawling %s | Visited: %s | Pending: %s",
                url,
                len(self.visited),
                len(self.queue)
            )

            result = self.crawl_page(url)
            self.results.append(result)

            for link in result["internal_links"]:
                self.add_url(link)

            time.sleep(self.delay)

        return {
            "website": self.start_url,
            "total_discovered": len(self.discovered),
            "total_crawled": len(self.visited),
            "pending_urls": len(self.queue),
            "pages": self.results
        }


def main():
    parser = argparse.ArgumentParser(
        description="Website SEO Audit Crawler"
    )

    parser.add_argument("url", help="Website URL")

    parser.add_argument(
        "--delay",
        type=float,
        default=1.0,
        help="Delay between page requests"
    )

    parser.add_argument(
        "--max-pages",
        type=int,
        default=None,
        help="Optional page limit; default is unlimited"
    )

    parser.add_argument(
        "--output",
        default="crawl-results.json",
        help="Output JSON file"
    )

    args = parser.parse_args()

    crawler = WebsiteCrawler(
        args.url,
        delay=args.delay,
        max_pages=args.max_pages
    )

    report = crawler.run()

    with open(
        args.output, "w", encoding="utf-8"
    ) as output_file:
        json.dump(
            report,
            output_file,
            indent=2,
            ensure_ascii=False
        )

    print("\nCrawl completed.")
    print("Discovered:", report["total_discovered"])
    print("Crawled:", report["total_crawled"])
    print("Pending:", report["pending_urls"])
    print("Report:", args.output)


if __name__ == "__main__":
    main()
