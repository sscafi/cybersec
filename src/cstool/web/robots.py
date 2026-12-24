"""Fetch robots.txt and optionally list sitemap URLs. Not access control."""

from __future__ import annotations

from urllib.parse import urlparse

from cstool.common.auth import remind_authorized
from cstool.common.config import load_config
from cstool.common.output import fail, info, ok, warn

SITEMAP_CAP = 50


def _origin(url: str) -> str:
    if "://" not in url:
        url = "https://" + url
    parsed = urlparse(url)
    if not parsed.netloc:
        raise ValueError("could not parse host from url")
    return f"{parsed.scheme}://{parsed.netloc}"


def run_robots(url: str, fetch_sitemaps: bool = False) -> int:
    try:
        import requests
    except ImportError as exc:
        fail(f"requires requests ({exc})")
        return 1

    try:
        origin = _origin(url.strip())
    except ValueError as exc:
        fail(str(exc))
        return 1

    remind_authorized()
    warn("robots.txt is a polite request, not a lock. Hidden ≠ authorized, listed ≠ public data you may scrape.")
    robots_url = origin.rstrip("/") + "/robots.txt"
    cfg = load_config()
    timeout = float(cfg["defaults"]["http_timeout"])
    info(f"GET {robots_url}")
    try:
        response = requests.get(robots_url, timeout=timeout)
    except requests.RequestException as exc:
        fail(str(exc))
        return 1

    if response.status_code == 404:
        warn("no robots.txt (404). That is normal and not a finding by itself.")
        return 0
    if response.status_code >= 400:
        fail(f"status {response.status_code}")
        return 1

    ok(f"status {response.status_code}")
    print(response.text.rstrip() or "(empty body)")

    sitemaps = []
    for line in response.text.splitlines():
        if line.lower().startswith("sitemap:"):
            sitemaps.append(line.split(":", 1)[1].strip())

    if not fetch_sitemaps:
        if sitemaps:
            info("sitemap URL(s) listed — pass --sitemaps to fetch the first one (capped)")
            for item in sitemaps:
                print(f"  {item}")
        return 0

    if not sitemaps:
        warn("no Sitemap: lines to fetch")
        return 0

    sitemap_url = sitemaps[0]
    info(f"GET sitemap {sitemap_url} (first {SITEMAP_CAP} loc tags)")
    try:
        sm = requests.get(sitemap_url, timeout=timeout)
        sm.raise_for_status()
    except requests.RequestException as exc:
        fail(str(exc))
        return 1

    locs = []
    for piece in sm.text.split("<loc>")[1:]:
        loc = piece.split("</loc>", 1)[0].strip()
        if loc:
            locs.append(loc)
        if len(locs) >= SITEMAP_CAP:
            break
    ok(f"listed {len(locs)} URL(s) (cap {SITEMAP_CAP}; not a crawl)")
    for loc in locs:
        print(f"  {loc}")
    return 0
