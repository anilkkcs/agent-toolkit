import json
import argparse
from collections import defaultdict
from urllib.parse import urlparse


class TechnicalSEOAudit:

    def __init__(self, input_file):
        with open(input_file, "r", encoding="utf-8") as file:
            self.data = json.load(file)

        self.pages = self.data.get("pages", [])
        self.issues = []

    def add_issue(self, category, severity, issue, url, evidence, fix):
        self.issues.append({
            "category": category,
            "severity": severity,
            "issue": issue,
            "url": url,
            "evidence": evidence,
            "recommended_fix": fix
        })

    def check_http_status(self):
        for page in self.pages:
            url = page.get("url", "")
            status = page.get("status_code")

            if status is None:
                self.add_issue(
                    "Technical SEO",
                    "High",
                    "Page could not be accessed",
                    url,
                    page.get("error", "No HTTP response"),
                    "Check server availability, access restrictions and URL."
                )

            elif status in (404, 410):
                self.add_issue(
                    "Technical SEO",
                    "High",
                    "Broken page",
                    url,
                    f"HTTP status: {status}",
                    "Restore the page or redirect it to a relevant replacement."
                )

            elif status >= 500:
                self.add_issue(
                    "Technical SEO",
                    "Critical",
                    "Server error",
                    url,
                    f"HTTP status: {status}",
                    "Investigate server errors and restore page availability."
                )

            elif status in (301, 302, 307, 308):
                self.add_issue(
                    "Technical SEO",
                    "Medium",
                    "Redirect detected",
                    url,
                    f"HTTP status: {status}; destination: {page.get('final_url')}",
                    "Review the redirect and update internal links to the final destination."
                )

    def check_titles(self):
        title_groups = defaultdict(list)

        for page in self.pages:
            if page.get("status_code") != 200:
                continue

            title = (page.get("title") or "").strip()
            url = page.get("url", "")

            if not title:
                self.add_issue(
                    "On-Page SEO",
                    "High",
                    "Missing title tag",
                    url,
                    "No title tag detected.",
                    "Add a unique and relevant title describing the page."
                )
                continue

            title_groups[title.lower()].append(url)

            if len(title) > 60:
                self.add_issue(
                    "On-Page SEO",
                    "Low",
                    "Long title tag",
                    url,
                    f"Title length: {len(title)} characters.",
                    "Review the title for clarity and avoid unnecessary wording."
                )

        for title, urls in title_groups.items():
            if len(urls) > 1:
                for url in urls:
                    self.add_issue(
                        "On-Page SEO",
                        "Medium",
                        "Duplicate title tag",
                        url,
                        f"Duplicate title: {title}. Affected pages: {len(urls)}.",
                        "Write a distinct title that reflects each page's content."
                    )

    def check_meta_descriptions(self):
        description_groups = defaultdict(list)

        for page in self.pages:
            if page.get("status_code") != 200:
                continue

            description = (
                page.get("meta_description") or ""
            ).strip()

            url = page.get("url", "")

            if not description:
                self.add_issue(
                    "On-Page SEO",
                    "Medium",
                    "Missing meta description",
                    url,
                    "No meta description detected.",
                    "Write a relevant description that accurately summarises the page."
                )
                continue

            description_groups[description.lower()].append(url)

            if len(description) > 160:
                self.add_issue(
                    "On-Page SEO",
                    "Low",
                    "Long meta description",
                    url,
                    f"Description length: {len(description)} characters.",
                    "Review the description for clarity and conciseness."
                )

        for description, urls in description_groups.items():
            if len(urls) > 1:
                for url in urls:
                    self.add_issue(
                        "On-Page SEO",
                        "Medium",
                        "Duplicate meta description",
                        url,
                        f"Identical descriptions found on {len(urls)} pages.",
                        "Write unique descriptions for pages with different purposes."
                    )

    def check_headings(self):
        for page in self.pages:
            if page.get("status_code") != 200:
                continue

            url = page.get("url", "")
            headings = page.get("h1", [])

            if not headings:
                self.add_issue(
                    "On-Page SEO",
                    "Medium",
                    "Missing H1 heading",
                    url,
                    "No H1 heading detected.",
                    "Add a descriptive main heading where appropriate."
                )

            elif len(headings) > 1:
                self.add_issue(
                    "On-Page SEO",
                    "Low",
                    "Multiple H1 headings",
                    url,
                    f"Detected {len(headings)} H1 headings.",
                    "Review the heading structure and ensure the main topic is clear."
                )

    def check_canonical(self):
        crawled_urls = {
            page.get("url") for page in self.pages
        }

        for page in self.pages:
            if page.get("status_code") != 200:
                continue

            url = page.get("url", "")
            canonical = page.get("canonical")

            if not canonical:
                self.add_issue(
                    "Indexability",
                    "Medium",
                    "Missing canonical tag",
                    url,
                    "No canonical URL detected.",
                    "Review whether the page needs a canonical declaration."
                )
                continue

            if canonical != url and canonical not in crawled_urls:
                self.add_issue(
                    "Indexability",
                    "Medium",
                    "Canonical target not found in crawl",
                    url,
                    f"Canonical target: {canonical}",
                    "Verify that the canonical destination exists and is accessible."
                )

    def check_robots_meta(self):
        for page in self.pages:
            if page.get("status_code") != 200:
                continue

            robots = (
                page.get("robots_meta") or ""
            ).lower()

            if "noindex" in robots:
                self.add_issue(
                    "Indexability",
                    "Medium",
                    "Noindex directive detected",
                    page.get("url", ""),
                    f"Robots meta: {robots}",
                    "Verify that the noindex directive is intentional."
                )

    def check_word_count(self):
        for page in self.pages:
            if page.get("status_code") != 200:
                continue

            count = page.get("word_count", 0)

            if count < 100:
                self.add_issue(
                    "Content",
                    "Low",
                    "Potentially low-content page",
                    page.get("url", ""),
                    f"Detected approximately {count} words.",
                    "Review page purpose and whether additional useful content is needed."
                )

    def check_duplicate_content(self):
        hash_groups = defaultdict(list)

        for page in self.pages:
            if page.get("status_code") != 200:
                continue

            content_hash = page.get("html_hash")

            if content_hash:
                hash_groups[content_hash].append(
                    page.get("url", "")
                )

        for content_hash, urls in hash_groups.items():
            if len(urls) > 1:
                for url in urls:
                    self.add_issue(
                        "Content",
                        "Medium",
                        "Identical HTML content detected",
                        url,
                        f"Matching HTML hash: {content_hash}",
                        "Compare the pages and investigate whether duplicate URLs should be consolidated."
                    )

    def check_internal_links(self):
        status_by_url = {
            page.get("url"): page.get("status_code")
            for page in self.pages
        }

        for page in self.pages:
            source = page.get("url", "")

            for target in page.get("internal_links", []):
                status = status_by_url.get(target)

                if status in (404, 410):
                    self.add_issue(
                        "Internal Linking",
                        "High",
                        "Broken internal link",
                        source,
                        f"Link destination {target} returned HTTP {status}.",
                        "Update or remove the broken internal link."
                    )

    def run(self):
        self.check_http_status()
        self.check_titles()
        self.check_meta_descriptions()
        self.check_headings()
        self.check_canonical()
        self.check_robots_meta()
        self.check_word_count()
        self.check_duplicate_content()
        self.check_internal_links()

        summary = defaultdict(int)

        for issue in self.issues:
            summary[issue["severity"]] += 1

        return {
            "website": self.data.get("website"),
            "pages_crawled": self.data.get("total_crawled", 0),
            "issues_found": len(self.issues),
            "severity_summary": dict(summary),
            "issues": self.issues
        }


def main():
    parser = argparse.ArgumentParser(
        description="Technical SEO Audit"
    )

    parser.add_argument(
        "input",
        help="Crawler JSON file"
    )

    parser.add_argument(
        "--output",
        default="technical-audit.json"
    )

    args = parser.parse_args()

    audit = TechnicalSEOAudit(args.input)
    report = audit.run()

    with open(
        args.output, "w", encoding="utf-8"
    ) as file:
        json.dump(
            report,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("Technical SEO Audit Completed")
    print("Pages analysed:", report["pages_crawled"])
    print("Issues found:", report["issues_found"])
    print("Severity:", report["severity_summary"])
    print("Report saved:", args.output)


if __name__ == "__main__":
    main()
