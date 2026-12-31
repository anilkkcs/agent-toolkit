"""Technical and on-page audit. Usage: python audit.py crawl-results.json"""
import argparse
import json
from collections import defaultdict

ORDER = ["Critical", "High", "Medium", "Low"]


def audit(data):
    pages = data["pages"]
    found = {}

    def add(severity, issue, url, fix):
        entry = found.setdefault(issue, {"severity": severity, "issue": issue, "fix": fix, "urls": []})
        if url not in entry["urls"]:
            entry["urls"].append(url)

    status = {p["url"]: p["status_code"] for p in pages}
    titles, descriptions = defaultdict(list), defaultdict(list)

    for p in pages:
        url, code = p["url"], p["status_code"]
        if p["blocked"]:
            add("Medium", "Blocked by robots.txt", url, "Confirm the block is intended.")
            continue
        if code is None:
            add("High", "Page not reachable", url, "Check server and URL.")
        elif code >= 500:
            add("Critical", "Server error (5xx)", url, "Fix the server error.")
        elif code >= 400:
            add("High", "Client error (4xx)", url, "Restore or redirect the page.")
        elif code >= 300:
            add("Medium", "Redirect", url, "Link directly to the final URL.")
        for link in p["internal_links"]:
            if (status.get(link) or 0) >= 400:
                add("High", "Links to a broken page", url, "Update or remove the link.")

        if "title" not in p:  # not a parsed HTML page
            continue
        if "noindex" in (p["robots_meta"] + p["x_robots_tag"]).lower():
            add("High", "Noindex page", url, "Remove noindex if the page should rank.")

        title, description = p["title"].strip(), p["meta_description"].strip()
        if title:
            titles[title.lower()].append(url)
            if len(title) > 60:
                add("Low", "Long title", url, "Shorten so it is not cut off in results.")
        else:
            add("High", "Missing title", url, "Add a unique title.")
        if description:
            descriptions[description.lower()].append(url)
        else:
            add("Medium", "Missing meta description", url, "Add a description.")
        if not p["h1"]:
            add("Medium", "Missing H1", url, "Add a main heading.")
        elif len(p["h1"]) > 1:
            add("Low", "Multiple H1", url, "Check the heading structure.")
        if not p["canonical"]:
            add("Low", "Missing canonical", url, "Add a canonical tag.")
        if p["images_without_alt"]:
            add("Low", "Images without alt text", url, "Add alt text to meaningful images.")
        if not p["schema_blocks"]:
            add("Low", "No JSON-LD structured data", url, "Add schema that matches the content.")
        if p["word_count"] < 100:
            add("Low", "Possibly thin content", url, "Review whether the page needs more content.")

    for groups, name in ((titles, "Duplicate title"), (descriptions, "Duplicate meta description")):
        for urls in groups.values():
            if len(urls) > 1:
                for url in urls:
                    add("Medium", name, url, "Write a unique one for each page.")

    return sorted(found.values(), key=lambda e: (ORDER.index(e["severity"]), -len(e["urls"])))


def report(data, issues):
    lines = [f"# SEO Audit: {data['website']}", "",
             f"Pages crawled: {data['total_crawled']}. Pending: {data['pending_urls']}.", ""]
    for e in issues:
        lines += [f"## [{e['severity']}] {e['issue']} ({len(e['urls'])} pages)", f"Fix: {e['fix']}", ""]
        lines += [f"- {url}" for url in e["urls"][:20]]
        if len(e["urls"]) > 20:
            lines.append(f"- ...and {len(e['urls']) - 20} more")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("--output", default="seo-report.md")
    args = parser.parse_args()
    with open(args.input, encoding="utf-8") as file:
        data = json.load(file)
    issues = audit(data)
    with open(args.output, "w", encoding="utf-8") as file:
        file.write(report(data, issues))
    print(f"{len(issues)} issue types. Saved {args.output}")
