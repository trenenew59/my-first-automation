
import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urljoin, urlparse

SITE = "https://velvetpawsbd.blogspot.com/"
TODAY = datetime.now(ZoneInfo("Asia/Dhaka")).strftime("%Y-%m-%d")

os.makedirs("reports", exist_ok=True)

report = [
    "# Daily Website & SEO Report",
    f"\nDate: {TODAY}",
    f"\nWebsite: {SITE}"
]

headers = {"User-Agent": "Mozilla/5.0"}

try:
    response = requests.get(SITE, headers=headers, timeout=30)
    report += [
        "\n## Website Status",
        f"- HTTP Status: {response.status_code}"
    ]
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    title = soup.title.get_text(strip=True) if soup.title else ""
    meta = soup.find("meta", attrs={"name": "description"})
    description = meta.get("content", "") if meta else ""

    report += [
        "\n## SEO Analysis",
        f"- Title: {title or 'Missing'}",
        f"- Title Length: {len(title)}",
        f"- Meta Description: {description or 'Missing'}",
        f"- Description Length: {len(description)}",
        f"- H1 Count: {len(soup.find_all('h1'))}"
    ]

    for h in soup.find_all("h1"):
        report.append(f"- H1: {h.get_text(strip=True)}")

    images = soup.find_all("img")
    missing_alt = [
        img for img in images
        if not img.get("alt", "").strip()
    ]

    report += [
        "\n## Image SEO",
        f"- Total Images: {len(images)}",
        f"- Missing Alt Text: {len(missing_alt)}"
    ]

    links = soup.find_all("a", href=True)
    internal = [
        a for a in links
        if urlparse(urljoin(SITE, a["href"])).netloc
        == urlparse(SITE).netloc
    ]

    report += [
        "\n## Link Analysis",
        f"- Total Links: {len(links)}",
        f"- Internal Links: {len(internal)}"
    ]

    report.append("\n## Sitemap & Robots")

    for path in ["robots.txt", "sitemap.xml"]:
        try:
            r = requests.get(
                urljoin(SITE, path),
                headers=headers,
                timeout=15
            )
            report.append(f"- {path}: HTTP {r.status_code}")
        except requests.RequestException:
            report.append(f"- {path}: Check failed")

    report += [
        "\n## Recommendations",
        "- Review SEO title and meta description.",
        "- Improve missing image alt text.",
        "- Review heading structure.",
        "- Check sitemap and robots.txt.",
        "\n## Limitations",
        "- Basic homepage audit only.",
        "- Google ranking and organic traffic are not measured.",
        "- Broken links and Core Web Vitals are not fully tested."
    ]

except requests.RequestException as e:
    report += [
        "\n## Audit Error",
        f"- Website check failed: {e}"
    ]

filename = f"reports/{TODAY}.md"

with open(filename, "w", encoding="utf-8") as f:
    f.write("\n".join(report))

print(f"SEO report saved: {filename}")
