"""Collect each catalog product's official packshot URL (og:image / twitter:image) from its
verified source page. Stores URLs only (no image files). Products without one keep an icon.

    python3 scripts/fetch_product_images.py
"""

import csv
import json
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "database/seed/product_catalog_100_cleaned.csv"
OUT = ROOT / "backend/app/data/product_images.json"
PAT = re.compile(
    r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)(?::src)?["\'][^>]*content=["\']([^"\']+)'
    r'|<meta[^>]+content=["\']([^"\']+)["\'][^>]*(?:property|name)=["\'](?:og:image|twitter:image)["\']',
    re.I,
)


def fetch(url: str) -> str | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research prototype)"})
        html = urllib.request.urlopen(req, timeout=20).read(600_000).decode("utf-8", "ignore")
    except Exception:
        return None
    m = PAT.search(html)
    if not m:
        return None
    img = (m.group(1) or m.group(2)).strip().replace("&amp;", "&")
    if img.startswith("//"):
        img = "https:" + img
    return img if img.startswith("https://") else None


rows = list(csv.DictReader(CSV.open(encoding="utf-8")))
urls = sorted({r["source_url"].strip() for r in rows if r.get("source_url", "").strip()})
with ThreadPoolExecutor(12) as ex:
    found = dict(zip(urls, ex.map(fetch, urls), strict=True))
result = {u: i for u, i in found.items() if i}
OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"{len(result)}/{len(urls)} product images found -> {OUT.relative_to(ROOT)}")
