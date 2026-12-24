"""DNS record lookup and reverse lookup for classroom use."""

from __future__ import annotations

import ipaddress
import socket

from cstool.common.auth import remind_authorized
from cstool.common.config import load_config
from cstool.common.output import fail, info, ok, warn

DEFAULT_TYPES = ("A", "AAAA", "MX", "TXT", "NS", "CNAME")


def _parse_types(text: str) -> list[str]:
    types = [part.strip().upper() for part in text.split(",") if part.strip()]
    return types or list(DEFAULT_TYPES)


def _is_ip(name: str) -> bool:
    try:
        ipaddress.ip_address(name)
        return True
    except ValueError:
        return False


def _reverse_stdlib(name: str) -> int:
    try:
        host, aliases, ips = socket.gethostbyaddr(name)
    except socket.herror as exc:
        fail(f"reverse lookup failed: {exc}")
        return 1
    ok(f"PTR ~ {host}")
    for alias in aliases:
        print(f"  alias {alias}")
    for ip in ips:
        print(f"  address {ip}")
    return 0


def run_dns(name: str, types: str = "A,AAAA,MX,TXT,NS,CNAME") -> int:
    name = name.strip().rstrip(".")
    if not name:
        fail("name is required")
        return 1
    remind_authorized("Query public DNS for names you are allowed to investigate.")
    cfg = load_config()
    timeout = float(cfg["defaults"].get("dns_timeout", 3))

    if _is_ip(name):
        info(f"reverse lookup {name}")
        return _reverse_stdlib(name)

    wanted = _parse_types(types)
    info(f"DNS lookup {name} types={','.join(wanted)}")

    try:
        import dns.exception
        import dns.resolver
    except ImportError:
        warn("dnspython not installed — falling back to A/AAAA via socket.getaddrinfo")
        return _fallback_a_aaaa(name)

    resolver = dns.resolver.Resolver()
    resolver.lifetime = timeout
    any_ok = False
    for rtype in wanted:
        try:
            answer = resolver.resolve(name, rtype)
        except dns.resolver.NXDOMAIN:
            fail(f"{rtype}: NXDOMAIN")
            continue
        except dns.resolver.NoAnswer:
            warn(f"{rtype}: no records")
            continue
        except dns.exception.DNSException as exc:
            fail(f"{rtype}: {exc}")
            continue
        any_ok = True
        ok(f"{rtype}")
        for rec in answer:
            print(f"  {rec.to_text()}")
    return 0 if any_ok else 1


def _fallback_a_aaaa(name: str) -> int:
    found = 0
    try:
        infos = socket.getaddrinfo(name, None)
    except socket.gaierror as exc:
        fail(f"getaddrinfo failed: {exc}")
        return 1
    seen: set[str] = set()
    for info_row in infos:
        ip = info_row[4][0]
        if ip in seen:
            continue
        seen.add(ip)
        ok(ip)
        found += 1
    return 0 if found else 1
