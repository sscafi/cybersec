"""Download .js files referenced by script tags on a page you are allowed to fetch."""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urljoin, urlparse

from cstool.common.auth import remind_authorized
from cstool.common.config import load_config
from cstool.common.output import fail, info, ok, warn


def _unique_path(directory: Path, filename: str) -> Path:
    if not filename:
        filename = "download.js"
    dest = directory / filename
    if not dest.exists():
        return dest
    stem = dest.stem
    suffix = dest.suffix or ".js"
    n = 1
    while True:
        candidate = directory / f"{stem}_{n}{suffix}"
        if not candidate.exists():
            return candidate
        n += 1


def run_fetch_js(url: str, out_dir: Path | None = None) -> int:
    try:
        import requests
        from bs4 import BeautifulSoup
    except ImportError as exc:
        fail(f"JS download requires requests and beautifulsoup4 ({exc})")
        return 1

    cfg = load_config()
    timeout = float(cfg["defaults"]["http_timeout"])
    destination = Path(out_dir) if out_dir is not None else Path("js_libraries")

    url = url.strip()
    if not url:
        fail("url is required")
        return 1

    remind_authorized("Only fetch pages you are allowed to request.")
    info(f"fetching HTML from {url}")
    try:
        page = requests.get(url, timeout=timeout)
    except requests.RequestException as exc:
        fail(f"failed to fetch {url}: {exc}")
        return 1

    if page.status_code != 200:
        fail(f"failed to retrieve {url}. Status code: {page.status_code}")
        return 1

    soup = BeautifulSoup(page.text, "html.parser")
    script_tags = soup.find_all("script", src=True)
    js_tags = [tag for tag in script_tags if str(tag.get("src", "")).endswith(".js")]
    if not js_tags:
        warn("no <script src=\"...js\"> tags found")
        return 0

    destination.mkdir(parents=True, exist_ok=True)
    saved = 0
    errors = 0
    for tag in js_tags:
        js_url = str(tag["src"])
        absolute = urljoin(url, js_url)
        filename = Path(urlparse(js_url).path).name
        save_path = _unique_path(destination, filename)
        try:
            js_response = requests.get(absolute, timeout=timeout)
            js_response.raise_for_status()
            save_path.write_bytes(js_response.content)
        except requests.RequestException as exc:
            errors += 1
            fail(f"failed to download {absolute}: {exc}")
            continue
        except OSError as exc:
            errors += 1
            fail(f"failed to write {save_path}: {exc}")
            continue
        saved += 1
        ok(f"downloaded {absolute} => {save_path}")

    info(f"saved {saved} file(s), {errors} error(s)")
    return 1 if errors else 0
