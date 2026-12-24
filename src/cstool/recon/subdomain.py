"""Merged subdomain name checks (DNS + optional HTTP reachability).

DNS mode follows the original scripts: socket.gethostbyname with a per-name
try/except so one NXDOMAIN does not abort the rest. Threading is optional.

HTTP mode GETs http://{label}.{domain} and reports that an HTTP response
arrived — not that the name is owned or "valid". Requires a user-supplied
wordlist. This is not a pentest enumerator.
"""

from __future__ import annotations

import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from cstool.common.auth import remind_authorized
from cstool.common.config import load_config
from cstool.common.output import fail, info, ok, warn

DEFAULT_DNS_NAMES = ["www", "mail", "ftp", "admin"]
MAX_THREADS = 16


def _cap_threads(threads: int) -> int:
    cfg = load_config()
    configured = int(cfg.get("defaults", {}).get("max_threads", MAX_THREADS))
    cap = max(1, min(configured, MAX_THREADS))
    if threads < 1:
        return 1
    if threads > cap:
        warn(f"capping threads at {cap} (educational toolkit, not a mass scanner)")
        return cap
    return threads


def load_labels(wordlist: Path | None, *, required: bool) -> list[str]:
    if wordlist is None:
        if required:
            fail(
                "HTTP mode requires --wordlist PATH. This toolkit does not ship "
                "subdomain dictionaries. See wordlists/README.md."
            )
            raise FileNotFoundError("wordlist required for HTTP mode")
        return list(DEFAULT_DNS_NAMES)

    if not wordlist.is_file():
        fail(f"wordlist not found: {wordlist}")
        raise FileNotFoundError(str(wordlist))

    labels: list[str] = []
    for raw in wordlist.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        labels.append(line)
    if not labels:
        fail(f"wordlist is empty: {wordlist}")
        raise ValueError("empty wordlist")
    return labels


def _lookup_dns(domain: str, label: str) -> tuple[str, str | None]:
    fqdn = f"{label}.{domain}"
    try:
        ip_address = socket.gethostbyname(fqdn)
        return fqdn, ip_address
    except socket.error:
        return fqdn, None


def _probe_http(domain: str, label: str, timeout: float) -> tuple[str, int | None]:
    url = f"http://{label}.{domain}"
    try:
        import requests
    except ImportError as exc:
        raise RuntimeError(f"HTTP mode requires requests ({exc})") from exc

    try:
        response = requests.get(url, timeout=timeout)
        return url, response.status_code
    except requests.RequestException:
        return url, None


def run_subdomain(
    domain: str,
    mode: str = "dns",
    wordlist: Path | None = None,
    threads: int = 4,
) -> int:
    domain = domain.strip().rstrip(".")
    if not domain:
        fail("domain is required")
        return 1
    remind_authorized("Name checks are for domains you own or are assigned.")

    mode = mode.lower().strip()
    cfg = load_config()
    workers = _cap_threads(threads)

    try:
        if mode == "http":
            labels = load_labels(wordlist, required=True)
        elif mode == "dns":
            labels = load_labels(wordlist, required=False)
        else:
            fail(f"unknown mode {mode!r} (use dns or http)")
            return 1
    except (FileNotFoundError, ValueError):
        return 1

    if mode == "dns":
        timeout = float(cfg["defaults"]["dns_timeout"])
        info(f"DNS lookup of {len(labels)} name(s) under {domain} (threads={workers})")
        resolved = 0
        previous_timeout = socket.getdefaulttimeout()
        socket.setdefaulttimeout(timeout)
        try:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                futures = [pool.submit(_lookup_dns, domain, label) for label in labels]
                for future in as_completed(futures):
                    fqdn, ip_address = future.result()
                    if ip_address is None:
                        continue
                    resolved += 1
                    ok(f"DNS resolved {fqdn} -> {ip_address}")
        finally:
            socket.setdefaulttimeout(previous_timeout)
        info(f"DNS lookup complete: {resolved} resolved, {len(labels) - resolved} not found")
        return 0

    timeout = float(cfg["defaults"]["http_timeout"])
    info(
        f"HTTP GET of {len(labels)} name(s) under {domain} (threads={workers}). "
        "A response means HTTP answered, not that you own the name."
    )
    hits = 0

    def http_work(label: str) -> tuple[str, int | None]:
        return _probe_http(domain, label, timeout)

    try:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(http_work, label) for label in labels]
            for future in as_completed(futures):
                url, status = future.result()
                if status is None:
                    continue
                hits += 1
                ok(f"HTTP responded {status} {url}")
    except RuntimeError as exc:
        fail(str(exc))
        return 1

    info(f"HTTP check complete: {hits} responded, {len(labels) - hits} did not")
    return 0
