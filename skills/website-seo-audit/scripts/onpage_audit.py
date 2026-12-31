
import argparse
import json
from collections import defaultdict


class OnPageSEOAudit:

    def __init__(self, input_file):
        with open(input_file, "r", encoding="utf-8") as file:
            self.data = json.load(file)

        self.pages = self.data.get("pages", [])
        self.issues = []

    def add_issue(self, url, severity, issue, evidence, recommendation):
        self.issues.append({
            "url": url,
            "severity": severity,
            "issue": issue,
            "evidence": evidence,
            "recommendation": recommendation
        })

    def audit_titles(self):
        titles = defaultdict(list)

        for page in self.pages:
            if page.get("status_code") != 200:
                continue

            url = page.get("url", "")
            title = (page.get("title") or "").strip()

            if not title:
                self.add_issue(
                    url, "High",
                    "Missing page title",
                    "No title detected.",
                    "Add a unique, descriptive page title."
                )
                continue

            titles[title.lower()].append(url)

            if len(title) < 15:
                self.add_issue(
                    url, "Low",
                    "Very short title",
                    f"Title length: {len(title)} characters.",
                    "Review whether the title describes the page adequately."
                )

            if len(title) > 60:
                self.add_issue(
                    url, "Low",
                    "Potentially long title",
                    f"Title length: {len(title)} characters.",
                    "Review the title for unnecessary wording."
                )

        for title, urls in titles.items():
            if len(urls) > 1:
                for url in urls:
                    self.add_issue(
                        url, "Medium",
                        "Duplicate page title",
                        f"Same title appears on {len(urls)} pages.",
                        "Create unique titles for pages with different purposes."
                    )

    def audit_meta_descriptions(self):
        descriptions = defaultdict(list)

        for page in self.pages:
            if page.get("status_code") != 200:
                continue

            url = page.get("url", "")
            description = (
                page.get("meta_description") or ""
            ).strip()

            if not description:
                self.add_issue(
                    url, "Medium",
                    "Missing meta description",
                    "No meta description found.",
                    "Write a relevant description of the page."
                )
                continue

            descriptions[description.lower()].append(url)

            if len(description) < 50:
                self.add_issue(
                    url, "Low",
                    "Short meta description",
                    f"Description length: {len(description)} characters.",
                    "Consider adding useful context if the description is incomplete."
                )

            if len(description) > 160:
                self.add_issue(
                    url, "Low",
                    "Long meta description",
                    f"Description length: {len(description)} characters.",
                    "Review the description for clarity and conciseness."
                )

        for description, urls in descriptions.items():
            if len(urls) > 1:
                for url in urls:
                    self.add_issue(
                        url, "Medium",
                        "Duplicate meta description",
                        f"Same description appears on {len(urls)} pages.",
                        "Write descriptions relevant to each individual page."
                    )

    def audit_headings(self):
        for page in self.pages:
            if page.get("status_code") != 200:
                continue

            url = page.get("url", "")
            headings = page.get("h1", [])

            if not headings:
                self.add_issue(
                    url, "Medium",
                    "Missing H1 heading",
                    "No H1 detected.",
                    "Add a clear main heading describing the page."
                )

            elif len(headings) > 1:
                self.add_issue(
                    url, "Low",
                    "Multiple H1 headings",
                    f"Found {len(headings)} H1 headings.",
                    "Review heading hierarchy and ensure the primary topic is clear."
                )

            for heading in headings:
                if not heading.strip():
                    self.add_issue(
                        url, "Low",
                        "Empty H1 heading",
                        "An empty H1 was detected.",
                        "Remove the empty heading or provide meaningful text."
                    )

    def audit_content(self):
        for page in self.pages:
            if page.get("status_code") != 200:
                continue

            url = page.get("url", "")
            word_count = page.get("word_count", 0)

            if word_count < 100:
                self.add_issue(
                    url, "Low",
                    "Potentially thin content",
                    f"Approximately {word_count} words detected.",
                    "Review the page purpose and add useful content if necessary."
                )

    def audit_canonical(self):
        for page in self.pages:
            if page.get("status_code") != 200:
                continue

            url = page.get("url", "")
            canonical = page.get("canonical")

            if not canonical:
                self.add_issue(
                    url, "Medium",
                    "Missing canonical",
                    "No canonical URL detected.",
                    "Check whether a canonical declaration is appropriate."
                )

    def run(self):
        self.audit_titles()
        self.audit_meta_descriptions()
        self.audit_headings()
        self.audit_content()
        self.audit_canonical()

        summary = defaultdict(int)

        for issue in self.issues:
            summary[issue["severity"]] += 1

        return {
            "website": self.data.get("website"),
            "pages_analysed": len([
                page for page in self.pages
                if page.get("status_code") == 200
            ]),
            "total_issues": len(self.issues),
            "severity_summary": dict(summary),
            "issues": self.issues
        }


def main():
    parser = argparse.ArgumentParser(
        description="On-Page SEO Audit"
    )

    parser.add_argument("input", help="Crawler JSON file")

    parser.add_argument(
        "--output",
        default="onpage-audit.json"
    )

    args = parser.parse_args()

    audit = OnPageSEOAudit(args.input)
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

    print("On-Page SEO Audit Completed")
    print("Pages analysed:", report["pages_analysed"])
    print("Issues found:", report["total_issues"])
    print("Report saved:", args.output)


if __name__ == "__main__":
    main()
