"""Interactive menu grouped the way an intro course is taught."""

from __future__ import annotations

from pathlib import Path

from cstool.common.auth import read_password
from cstool.common.output import fail, info, warn
from cstool.scanning.banner import parse_ports


def _prompt(label: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default is not None else ""
    value = input(f"{label}{suffix}: ").strip()
    if not value and default is not None:
        return default
    return value


def _pause(code: int) -> int:
    info(f"command finished with exit code {code}")
    return code


def run_menu() -> int:
    menu = """
Educational toolkit — authorized lab / learning use only.
  1) Foundations     doctor, subnet, dns, net check, ports
  2) Crypto          encode, hash, checksum, caesar, xor, fernet, password, hmac, jwt
  3) Network         banner, ping, traceroute, wifi, rf
  4) Web (defensive) headers, cert, robots, fetch-js
  5) Recon ethics    subdomain, certificate transparency
  6) Labs            catalog, path-traversal (authorized only)
  7) IR / writeups   file, hexdump, magic, email, strings, logs, notes
  q) quit
"""
    while True:
        print(menu)
        choice = input("choice: ").strip().lower()
        if choice in {"q", "quit", "exit"}:
            return 0
        try:
            if choice == "1":
                _pause(_foundations())
            elif choice == "2":
                _pause(_crypto())
            elif choice == "3":
                _pause(_network())
            elif choice == "4":
                _pause(_web())
            elif choice == "5":
                _pause(_recon())
            elif choice == "6":
                _pause(_labs())
            elif choice == "7":
                _pause(_ir())
            else:
                warn("unknown choice")
        except ValueError as exc:
            fail(str(exc))
            _pause(1)
        except EOFError:
            print()
            return 0


def _foundations() -> int:
    print("  a) doctor   b) subnet   c) dns   d) net check   e) ports   x) back")
    pick = input("foundations: ").strip().lower()
    if pick == "a":
        from cstool.doctor import run_doctor

        return run_doctor()
    if pick == "b":
        from cstool.network.subnet import run_subnet

        cidr = _prompt("cidr", "192.168.1.0/24")
        contains = _prompt("contains IP (optional)", "")
        return run_subnet(cidr=cidr, ip=None, mask=None, contains=contains or None)
    if pick == "c":
        from cstool.network.dns_lookup import run_dns

        return run_dns(name=_prompt("name", "example.com"))
    if pick == "d":
        from cstool.network.check import run_check

        host = _prompt("host (empty=config default)", "")
        port_raw = _prompt("port (empty=config default)", "")
        return run_check(
            host=host or None,
            port=int(port_raw) if port_raw else None,
        )
    if pick == "e":
        from cstool.reference.ports import run_ports

        port_raw = _prompt("port (empty=full table)", "")
        return run_ports(port=int(port_raw) if port_raw else None)
    return 0


def _crypto() -> int:
    print(
        "  a) encode  b) hash  c) checksum  d) identify  e) caesar  f) xor\n"
        "  g) fernet  h) password-hash  i) password-verify  j) hmac\n"
        "  k) jwt-decode  l) strength  x) back"
    )
    pick = input("crypto: ").strip().lower()
    if pick == "a":
        from cstool.crypto.encode import run_encode

        codec = _prompt("codec (base64/hex/url/rot13)", "base64")
        text = _prompt("text", "hello")
        decode = _prompt("decode? (y/n)", "n").lower() in {"y", "yes"}
        return run_encode(codec=codec, text=text, file=None, decode=decode)
    if pick == "b":
        from cstool.crypto.hashing import run_hash

        return run_hash(
            algo=_prompt("algo (md5/sha1/sha256/sha512)", "sha256"),
            text=_prompt("text", "hello"),
            file=None,
        )
    if pick == "c":
        from cstool.crypto.checksum import run_checksum

        return run_checksum(
            algo=_prompt("algo (crc32/adler32)", "crc32"),
            text=_prompt("text", "hello"),
            file=None,
        )
    if pick == "d":
        from cstool.crypto.hashing import run_identify

        return run_identify(_prompt("value"))
    if pick == "e":
        from cstool.crypto.classic import run_caesar

        return run_caesar(
            text=_prompt("text", "Attack at dawn"),
            shift=int(_prompt("shift", "3")),
            decode=_prompt("decode? (y/n)", "n").lower() in {"y", "yes"},
        )
    if pick == "f":
        from cstool.crypto.classic import run_xor

        decode = _prompt("decode? (y/n)", "n").lower() in {"y", "yes"}
        key = _prompt("key", "K")
        if decode:
            return run_xor(text=None, hex_in=_prompt("hex ciphertext"), key=key, decode=True)
        return run_xor(text=_prompt("text", "hello"), hex_in=None, key=key, decode=False)
    if pick == "g":
        from cstool.crypto.fernet_demo import run_fernet_demo

        return run_fernet_demo(message=_prompt("message", "Hello, World!"))
    if pick == "h":
        from cstool.crypto.password_store import run_password_hash

        return run_password_hash(password=read_password(None), algo=_prompt("algo (pbkdf2/scrypt)", "pbkdf2"))
    if pick == "i":
        from cstool.crypto.password_store import run_password_verify

        stored = _prompt("stored hash string")
        return run_password_verify(password=read_password(None), stored=stored)
    if pick == "j":
        from cstool.crypto.hmac_demo import run_hmac

        return run_hmac(
            message=_prompt("message", "hello"),
            key=_prompt("demo key", "classroom-key"),
            tamper=_prompt("tamper message (optional)", "") or None,
        )
    if pick == "k":
        from cstool.crypto.jwt_decode import run_jwt_decode

        return run_jwt_decode(_prompt("token"))
    if pick == "l":
        from cstool.crypto.strength import run_strength

        return run_strength(read_password(None))
    return 0


def _network() -> int:
    print("  a) banner  b) ping  c) traceroute  d) wifi  e) rf sim  f) rf explain  x) back")
    pick = input("network: ").strip().lower()
    if pick == "a":
        from cstool.scanning.banner import run_banner

        host = _prompt("host")
        ports_raw = _prompt("ports (comma-separated, empty=config default)", "")
        ports = parse_ports(ports_raw) if ports_raw else None
        return run_banner(host=host, ports=ports)
    if pick == "b":
        from cstool.network.ping import run_ping

        return run_ping(host=_prompt("host"), count=int(_prompt("count", "4")))
    if pick == "c":
        from cstool.network.traceroute import run_traceroute

        return run_traceroute(host=_prompt("host"), max_hops=int(_prompt("max hops", "15")))
    if pick == "d":
        from cstool.wireless.wifi import run_wifi_scan

        return run_wifi_scan()
    if pick == "e":
        from cstool.wireless.rf_sim import run_rf_sim

        show = _prompt("show matplotlib window? (y/n)", "n").lower() not in {"n", "no"}
        in_band = _prompt("in-band tones (recommended)? (y/n)", "y").lower() in {"y", "yes"}
        return run_rf_sim(show=show, in_band=in_band)
    if pick == "f":
        from cstool.wireless.rf_sim import run_rf_explain

        return run_rf_explain()
    return 0


def _web() -> int:
    print("  a) headers  b) cert  c) robots  d) fetch-js  x) back")
    pick = input("web: ").strip().lower()
    if pick == "a":
        from cstool.web.headers import run_headers

        return run_headers(_prompt("url"))
    if pick == "b":
        from cstool.web.cert import run_cert

        return run_cert(host=_prompt("host or URL"), port=None)
    if pick == "c":
        from cstool.web.robots import run_robots

        return run_robots(
            url=_prompt("url"),
            fetch_sitemaps=_prompt("fetch first sitemap? (y/n)", "n").lower() in {"y", "yes"},
        )
    if pick == "d":
        from cstool.web.js_download import run_fetch_js

        return run_fetch_js(url=_prompt("url"), out_dir=Path(_prompt("output directory", "js_libraries")))
    return 0


def _recon() -> int:
    print("  a) subdomain DNS/HTTP  b) certificate transparency  x) back")
    pick = input("recon: ").strip().lower()
    if pick == "a":
        from cstool.recon.subdomain import run_subdomain

        domain = _prompt("domain")
        mode = _prompt("mode (dns/http)", "dns").lower()
        wordlist_raw = _prompt("wordlist path (optional, required for http)", "")
        threads_raw = _prompt("threads", "4")
        wordlist = Path(wordlist_raw) if wordlist_raw else None
        return run_subdomain(domain=domain, mode=mode, wordlist=wordlist, threads=int(threads_raw))
    if pick == "b":
        from cstool.recon.ct import run_ct

        domain = _prompt("domain you own or are assigned")
        include = _prompt("include %.domain? (y/n)", "n").lower() in {"y", "yes"}
        return run_ct(domain=domain, include_subdomains=include)
    return 0


def _labs() -> int:
    print("  a) catalog  b) open topic  c) path-traversal dispatch  x) back")
    pick = input("labs: ").strip().lower()
    if pick == "a":
        from cstool.labs.catalog import run_catalog

        return run_catalog()
    if pick == "b":
        from cstool.labs.catalog import run_open

        topic = _prompt("topic id (e.g. sql-injection)")
        browser = _prompt("open official page in browser? (y/n)", "n").lower() in {"y", "yes"}
        return run_open(topic_id=topic, browser=browser)
    if pick == "c":
        from cstool.labs.dispatch import print_lab_warning, run_path_traversal

        print_lab_warning()
        lab_raw = _prompt("lab number (1, 2, 3, 5, 6)")
        url = _prompt("lab url")
        return run_path_traversal(lab=int(lab_raw), url=url)
    return 0


def _ir() -> int:
    print(
        "  a) file  b) hexdump  c) magic  d) strings  e) email headers\n"
        "  f) acl-sim  g) log parse  h) note add  i) note list  j) note export  x) back"
    )
    pick = input("ir: ").strip().lower()
    if pick == "a":
        from cstool.forensics.fileinfo import run_fileinfo

        return run_fileinfo(Path(_prompt("path")))
    if pick == "b":
        from cstool.forensics.hexdump import run_hexdump

        return run_hexdump(
            Path(_prompt("path")),
            offset=int(_prompt("offset", "0")),
            length=int(_prompt("length", "512")),
        )
    if pick == "c":
        from cstool.forensics.hexdump import run_magic

        return run_magic(Path(_prompt("path")))
    if pick == "d":
        from cstool.forensics.fileinfo import run_strings

        return run_strings(Path(_prompt("path")), minimum=int(_prompt("min length", "4")))
    if pick == "e":
        from cstool.forensics.email_headers import run_email_headers

        return run_email_headers(
            path=Path(_prompt("eml path", "docs/samples/phish-demo.eml")),
            text=None,
        )
    if pick == "f":
        from cstool.logging_sim.ip_acl import run_acl_sim

        return run_acl_sim(count=int(_prompt("count", "10")))
    if pick == "g":
        from cstool.logging_sim.parse import run_parse

        return run_parse(Path(_prompt("log file", "logs/intrusion.log")))
    if pick == "h":
        from cstool.notes.notebook import run_note_add

        return run_note_add(
            title=_prompt("title"),
            body=_prompt("body", ""),
            tag=_prompt("tag (optional)", ""),
        )
    if pick == "i":
        from cstool.notes.notebook import run_note_list

        return run_note_list()
    if pick == "j":
        from cstool.notes.notebook import run_note_export

        return run_note_export(Path(_prompt("output file", "writeup.md")))
    return 0
