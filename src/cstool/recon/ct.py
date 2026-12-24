"""Certificate Transparency names via crt.sh (public logs). Authorized domains only."""

from __future__ import annotations

from cstool.common.auth import remind_authorized
from cstool.common.config import load_config
from cstool.common.output import fail, info, ok, warn

CRT_SH = "https://crt.sh/"
NAME_CAP = 200
UA = "cybersec-toolkit/0.2 (educational classroom tool)"


def run_ct(domain: str, include_subdomains: bool = False) -> int:
    try:
        import requests
    except ImportError as exc:
        fail(f"requires requests ({exc})")
        return 1

    domain = domain.strip().lstrip("*.")
    if not domain or " " in domain:
        fail("provide a single domain, e.g. example.com")
        return 1

    remind_authorized(
        "Certificate Transparency is public. Still only query domains you own or are assigned."
    )
    query = f"%.{domain}" if include_subdomains else domain
    cfg = load_config()
    timeout = max(float(cfg["defaults"]["http_timeout"]), 15.0)
    info(f"crt.sh query {query!r} (public CT logs)")
    try:
        response = requests.get(
            CRT_SH,
            params={"q": query, "output": "json"},
            headers={"User-Agent": UA},
            timeout=timeout,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        fail(f"crt.sh request failed: {exc}")
        return 1

    try:
        rows = response.json()
    except ValueError:
        fail("crt.sh did not return JSON (the service is sometimes busy). Try again later.")
        return 1

    if not isinstance(rows, list):
        fail("unexpected crt.sh payload")
        return 1

    names: list[str] = []
    seen: set[str] = set()
    for row in rows:
        if not isinstance(row, dict):
            continue
        value = str(row.get("name_value") or "")
        for piece in value.splitlines():
            name = piece.strip().lower()
            if name and name not in seen:
                seen.add(name)
                names.append(name)
            if len(names) >= NAME_CAP:
                break
        if len(names) >= NAME_CAP:
            break

    if not names:
        warn("no names in this response")
        return 0
    ok(f"{len(names)} unique name(s) (cap {NAME_CAP})")
    if len(names) >= NAME_CAP:
        warn("truncated — CT can list many names; this is a classroom cap, not a full dump")
    for name in names:
        print(f"  {name}")
    info("A name in CT means a certificate was publicly logged, not that the host is live.")
    return 0
