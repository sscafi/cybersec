"""Fetch a URL and show status, redirects, security headers, and cookie flags."""

from __future__ import annotations

from cstool.common.auth import remind_authorized
from cstool.common.config import load_config
from cstool.common.output import fail, info, ok, warn

SECURITY_HEADERS = (
    "Strict-Transport-Security",
    "Content-Security-Policy",
    "X-Content-Type-Options",
    "X-Frame-Options",
    "Referrer-Policy",
    "Permissions-Policy",
    "Cross-Origin-Opener-Policy",
    "Cross-Origin-Resource-Policy",
)


def run_headers(url: str) -> int:
    try:
        import requests
    except ImportError as exc:
        fail(f"requires requests ({exc})")
        return 1

    url = url.strip()
    if not url:
        fail("url is required")
        return 1
    if "://" not in url:
        url = "https://" + url

    remind_authorized("Only fetch pages you are allowed to request.")
    cfg = load_config()
    timeout = float(cfg["defaults"]["http_timeout"])
    info(f"GET {url}")
    try:
        response = requests.get(url, timeout=timeout, allow_redirects=True)
    except requests.RequestException as exc:
        fail(str(exc))
        return 1

    if response.history:
        info("redirect chain:")
        for hop in response.history:
            print(f"  {hop.status_code} {hop.url}")
    ok(f"final {response.status_code} {response.url}")
    print(f"  elapsed {response.elapsed.total_seconds():.2f}s")

    print("\nresponse headers:")
    for key, value in response.headers.items():
        print(f"  {key}: {value}")

    print("\nsecurity headers (defensive checklist):")
    missing = []
    for name in SECURITY_HEADERS:
        value = response.headers.get(name)
        if value:
            ok(f"{name}: {value}")
        else:
            missing.append(name)
            warn(f"missing {name}")
    if missing:
        info("Missing does not automatically mean 'vulnerable' — it is a discussion prompt.")

    cookies = response.cookies
    print("\ncookie flags:")
    if not cookies:
        info("no cookies in this response jar")
    for cookie in cookies:
        flags = []
        if cookie.secure:
            flags.append("Secure")
        # requests Cookie.rest may hold httponly
        rest = getattr(cookie, "_rest", {}) or {}
        if any(k.lower() == "httponly" for k in rest):
            flags.append("HttpOnly")
        samesite = rest.get("samesite") or rest.get("SameSite")
        if samesite:
            flags.append(f"SameSite={samesite}")
        flag_txt = ", ".join(flags) if flags else "no Secure/HttpOnly/SameSite detected"
        print(f"  {cookie.name}: {flag_txt}")
        if not cookie.secure:
            warn(f"cookie {cookie.name!r} without Secure — browsers may send it on HTTP")
    return 0
