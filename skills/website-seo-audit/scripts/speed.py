"""Speed check with Google PageSpeed Insights. Usage: python speed.py https://example.com"""
import argparse
import os

import requests

API = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"


def summarise(data):
    lighthouse = data["lighthouseResult"]
    score = lighthouse["categories"]["performance"]["score"]
    lines = [f"Performance score: {'Not available' if score is None else round(score * 100)}",
             "", "Lab data (test run):"]
    for name, key in (("LCP", "largest-contentful-paint"), ("CLS", "cumulative-layout-shift"),
                      ("FCP", "first-contentful-paint"), ("Total Blocking Time", "total-blocking-time")):
        lines.append(f"- {name}: {lighthouse['audits'].get(key, {}).get('displayValue', 'Not available')}")

    field = data.get("loadingExperience", {}).get("metrics", {})
    lines += ["", "Field data (real users, 75th percentile):"]
    for name, key, scale, unit in (("LCP", "LARGEST_CONTENTFUL_PAINT_MS", 1000, " s"),
                                   ("INP", "INTERACTION_TO_NEXT_PAINT", 1, " ms"),
                                   ("CLS", "CUMULATIVE_LAYOUT_SHIFT_SCORE", 100, "")):
        value = field.get(key, {}).get("percentile")
        lines.append(f"- {name}: {'Not available' if value is None else f'{value / scale:g}{unit}'}")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    args = parser.parse_args()
    for strategy in ("mobile", "desktop"):
        params = {"url": args.url, "strategy": strategy, "category": "performance"}
        if os.getenv("PAGESPEED_API_KEY"):
            params["key"] = os.environ["PAGESPEED_API_KEY"]
        response = requests.get(API, params=params, timeout=120)
        if not response.ok:
            raise SystemExit(f"PageSpeed API error {response.status_code}. Set PAGESPEED_API_KEY or retry later.")
        print(f"\n## {strategy.title()}\n{summarise(response.json())}")
