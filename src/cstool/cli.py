"""Argparse CLI plus an interactive menu when no subcommand is given."""

from __future__ import annotations

import argparse
from pathlib import Path

from cstool import __version__
from cstool.common.auth import read_password
from cstool.common.output import fail, warn
from cstool.scanning.banner import parse_ports


def _port_list(text: str) -> list[int]:
    try:
        return parse_ports(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


DESCRIPTION = """Educational cybersecurity toolkit (lab / learning use only).

Classroom inspect / explain / record helpers, plus dispatch of original
legacy lab scripts. This is not a pentest distribution: no exploit engines,
password guessing, or payload generators.
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cybersec",
        description=DESCRIPTION,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("doctor", help="check Python, packages, config, and OS helpers")

    recon = sub.add_parser("recon", help="name lookup helpers (authorized domains)")
    recon_sub = recon.add_subparsers(dest="recon_cmd", required=True)
    sub_p = recon_sub.add_parser(
        "subdomain",
        help="DNS resolve common labels; optional HTTP GET with a wordlist",
    )
    sub_p.add_argument("--domain", required=True, help="base domain, e.g. example.com")
    sub_p.add_argument("--mode", choices=("dns", "http"), default="dns")
    sub_p.add_argument(
        "--wordlist",
        type=Path,
        default=None,
        help="one label per line (required for --mode http; not shipped)",
    )
    sub_p.add_argument("--threads", type=int, default=4)
    ct = recon_sub.add_parser("ct", help="Certificate Transparency names via crt.sh")
    ct.add_argument("--domain", required=True)
    ct.add_argument(
        "--include-subdomains",
        action="store_true",
        help="query %.domain (still public CT, still authorized domains only)",
    )

    scan = sub.add_parser("scan", help="learning scanners")
    scan_sub = scan.add_subparsers(dest="scan_cmd", required=True)
    banner = scan_sub.add_parser("banner", help="read the first bytes from TCP ports")
    banner.add_argument("--host", required=True)
    banner.add_argument(
        "--ports",
        type=_port_list,
        default=None,
        help="comma-separated, e.g. 22,80,443",
    )

    net = sub.add_parser("net", help="connectivity and DNS helpers")
    net_sub = net.add_subparsers(dest="net_cmd", required=True)
    net_check = net_sub.add_parser("check", help="TCP reachability probe (not a safety verdict)")
    net_check.add_argument("--host", default=None)
    net_check.add_argument("--port", type=int, default=None)
    dns_p = net_sub.add_parser("dns", help="A/AAAA/MX/TXT/NS/CNAME or reverse lookup")
    dns_p.add_argument("--name", required=True)
    dns_p.add_argument("--types", default="A,AAAA,MX,TXT,NS,CNAME")
    subnet = net_sub.add_parser("subnet", help="CIDR calculator")
    subnet.add_argument("--cidr", default=None, help="e.g. 192.168.1.0/24")
    subnet.add_argument("--ip", default=None)
    subnet.add_argument("--mask", default=None)
    subnet.add_argument("--contains", default=None, help="ask whether this IP is in the net")
    ping = net_sub.add_parser("ping", help="OS ping wrapper")
    ping.add_argument("--host", required=True)
    ping.add_argument("--count", type=int, default=4)
    tr = net_sub.add_parser("traceroute", help="OS tracert/traceroute wrapper")
    tr.add_argument("--host", required=True)
    tr.add_argument("--max-hops", type=int, default=15)

    wifi = sub.add_parser("wifi", help="Windows WLAN listing")
    wifi_sub = wifi.add_subparsers(dest="wifi_cmd", required=True)
    wifi_sub.add_parser("scan", help="netsh wlan show network mode=Bssid")

    rf = sub.add_parser("rf", help="synthetic RF plots (no hardware)")
    rf_sub = rf.add_subparsers(dest="rf_cmd", required=True)
    rf_sim = rf_sub.add_parser("simulate", help="numpy/matplotlib peak demo")
    rf_sim.add_argument("--no-show", action="store_true", help="skip plt.show()")
    rf_sim.add_argument(
        "--in-band",
        action="store_true",
        help="use tones below Nyquist so peaks are visible",
    )
    rf_sub.add_parser("explain", help="why the original sim often finds 0 peaks")

    web = sub.add_parser("web", help="authorized page helpers (defensive inspect)")
    web_sub = web.add_subparsers(dest="web_cmd", required=True)
    fetch_js = web_sub.add_parser("fetch-js", help="download .js files linked from a page")
    fetch_js.add_argument("--url", required=True)
    fetch_js.add_argument("--out", type=Path, default=Path("js_libraries"))
    headers = web_sub.add_parser("headers", help="status, redirects, security headers, cookies")
    headers.add_argument("--url", required=True)
    cert = web_sub.add_parser("cert", help="TLS certificate inspect")
    cert.add_argument("--host", required=True, help="hostname or URL")
    cert.add_argument("--port", type=int, default=None)
    robots = web_sub.add_parser("robots", help="robots.txt; optional sitemap list (capped)")
    robots.add_argument("--url", required=True)
    robots.add_argument("--sitemaps", action="store_true")

    crypto = sub.add_parser("crypto", help="local crypto / encoding demos")
    crypto_sub = crypto.add_subparsers(dest="crypto_cmd", required=True)
    fernet = crypto_sub.add_parser("fernet-demo", help="generate a key and round-trip a message")
    fernet.add_argument("--message", default="Hello, World!")
    encode = crypto_sub.add_parser("encode", help="base64 / hex / url / rot13")
    encode.add_argument("--codec", required=True, choices=("base64", "hex", "url", "rot13"))
    encode.add_argument("--text", default=None)
    encode.add_argument("--file", type=Path, default=None)
    encode.add_argument("--decode", action="store_true")
    hash_p = crypto_sub.add_parser("hash", help="md5/sha1/sha256/sha512 of text or file")
    hash_p.add_argument("--algo", required=True, choices=("md5", "sha1", "sha256", "sha512"))
    hash_p.add_argument("--text", default=None)
    hash_p.add_argument("--file", type=Path, default=None)
    ident = crypto_sub.add_parser("identify", help="heuristic hash/token format notes")
    ident.add_argument("--value", required=True)
    pw_hash = crypto_sub.add_parser("password-hash", help="salted pbkdf2/scrypt (not a cracker)")
    pw_hash.add_argument("--password", default=None, help="omit to prompt (hidden)")
    pw_hash.add_argument("--algo", choices=("pbkdf2", "scrypt"), default="pbkdf2")
    pw_ver = crypto_sub.add_parser("password-verify", help="check a password against a stored string")
    pw_ver.add_argument("--password", default=None)
    pw_ver.add_argument("--stored", required=True)
    hmac_p = crypto_sub.add_parser("hmac", help="HMAC-SHA256 + optional tamper demo")
    hmac_p.add_argument("--message", required=True)
    hmac_p.add_argument("--key", required=True)
    hmac_p.add_argument("--tamper", default=None)
    strength = crypto_sub.add_parser("strength", help="local complexity estimate (tiny denylist)")
    strength.add_argument("--password", default=None)
    jwt_p = crypto_sub.add_parser("jwt-decode", help="decode header/payload; does not verify or forge")
    jwt_p.add_argument("--token", required=True)
    caesar = crypto_sub.add_parser("caesar", help="Caesar shift demo (not encryption)")
    caesar.add_argument("--text", required=True)
    caesar.add_argument("--shift", type=int, default=3)
    caesar.add_argument("--decode", action="store_true")
    xor_p = crypto_sub.add_parser("xor", help="repeating-key XOR demo (not encryption)")
    xor_p.add_argument("--text", default=None)
    xor_p.add_argument("--hex", dest="hex_in", default=None, help="hex ciphertext for --decode")
    xor_p.add_argument("--key", required=True)
    xor_p.add_argument("--decode", action="store_true")
    checksum = crypto_sub.add_parser("checksum", help="CRC32 / Adler-32 (error detection, not a crypto hash)")
    checksum.add_argument("--algo", required=True, choices=("crc32", "adler32"))
    checksum.add_argument("--text", default=None)
    checksum.add_argument("--file", type=Path, default=None)

    log = sub.add_parser("log", help="local logging simulations and parsers")
    log_sub = log.add_subparsers(dest="log_cmd", required=True)
    acl = log_sub.add_parser("acl-sim", help="random 192.168.1.x vs config ACL map")
    acl.add_argument("--count", type=int, default=None, help="iterations (default 10)")
    parse = log_sub.add_parser("parse", help="summarize intrusion.log or combined access logs")
    parse.add_argument("--file", type=Path, required=True)

    lab = sub.add_parser("lab", help="authorized labs + reading catalog")
    lab_sub = lab.add_subparsers(dest="lab_cmd", required=True)
    pt = lab_sub.add_parser(
        "path-traversal",
        help="subprocess legacy/path_traversal_labN.py (lab 3 is syntax-broken)",
    )
    pt.add_argument("--lab", type=int, required=True, choices=(1, 2, 3, 5, 6))
    pt.add_argument("--url", required=True, help="lab URL the original script expected")
    lab_sub.add_parser("catalog", help="learning objectives and official reading links")
    lab_open = lab_sub.add_parser("open", help="print one topic; optionally open the official page")
    lab_open.add_argument("--topic", required=True)
    lab_open.add_argument("--browser", action="store_true")

    forensic = sub.add_parser("forensics", help="local file hashes, hex, magic, email headers")
    forensic_sub = forensic.add_subparsers(dest="forensics_cmd", required=True)
    f_file = forensic_sub.add_parser("file", help="size, timestamps, md5/sha1/sha256")
    f_file.add_argument("--path", type=Path, required=True)
    f_str = forensic_sub.add_parser("strings", help="printable ASCII strings")
    f_str.add_argument("--path", type=Path, required=True)
    f_str.add_argument("--min", dest="minimum", type=int, default=4)
    f_hex = forensic_sub.add_parser("hexdump", help="hex + ASCII dump (capped)")
    f_hex.add_argument("--path", type=Path, required=True)
    f_hex.add_argument("--offset", type=int, default=0)
    f_hex.add_argument("--length", type=int, default=512)
    f_magic = forensic_sub.add_parser("magic", help="magic bytes vs file extension")
    f_magic.add_argument("--path", type=Path, required=True)
    f_mail = forensic_sub.add_parser("email", help="parse local email headers (phishing literacy)")
    f_mail.add_argument("--file", type=Path, default=None)
    f_mail.add_argument("--text", default=None)

    note = sub.add_parser("note", help="markdown lab notebook")
    note_sub = note.add_subparsers(dest="note_cmd", required=True)
    n_add = note_sub.add_parser("add", help="write a timestamped markdown note")
    n_add.add_argument("--title", required=True)
    n_add.add_argument("--body", default="")
    n_add.add_argument("--tag", default="")
    note_sub.add_parser("list", help="list notes/")
    n_exp = note_sub.add_parser("export", help="concatenate notes to one markdown file")
    n_exp.add_argument("--out", type=Path, required=True)

    ref = sub.add_parser("ref", help="static classroom tables")
    ref_sub = ref.add_subparsers(dest="ref_cmd", required=True)
    ports = ref_sub.add_parser("ports", help="well-known ports (not a scan)")
    ports.add_argument("--port", type=int, default=None)
    return parser


def dispatch(args: argparse.Namespace) -> int:
    command = args.command
    if command == "doctor":
        from cstool.doctor import run_doctor

        return run_doctor()
    if command == "recon" and args.recon_cmd == "subdomain":
        from cstool.recon.subdomain import run_subdomain

        return run_subdomain(
            domain=args.domain,
            mode=args.mode,
            wordlist=args.wordlist,
            threads=args.threads,
        )
    if command == "recon" and args.recon_cmd == "ct":
        from cstool.recon.ct import run_ct

        return run_ct(domain=args.domain, include_subdomains=args.include_subdomains)
    if command == "scan" and args.scan_cmd == "banner":
        from cstool.scanning.banner import run_banner

        return run_banner(host=args.host, ports=args.ports)
    if command == "net" and args.net_cmd == "check":
        from cstool.network.check import run_check

        return run_check(host=args.host, port=args.port)
    if command == "net" and args.net_cmd == "dns":
        from cstool.network.dns_lookup import run_dns

        return run_dns(name=args.name, types=args.types)
    if command == "net" and args.net_cmd == "subnet":
        from cstool.network.subnet import run_subnet

        return run_subnet(cidr=args.cidr, ip=args.ip, mask=args.mask, contains=args.contains)
    if command == "net" and args.net_cmd == "ping":
        from cstool.network.ping import run_ping

        return run_ping(host=args.host, count=args.count)
    if command == "net" and args.net_cmd == "traceroute":
        from cstool.network.traceroute import run_traceroute

        return run_traceroute(host=args.host, max_hops=args.max_hops)
    if command == "wifi" and args.wifi_cmd == "scan":
        from cstool.wireless.wifi import run_wifi_scan

        return run_wifi_scan()
    if command == "rf" and args.rf_cmd == "simulate":
        from cstool.wireless.rf_sim import run_rf_sim

        return run_rf_sim(show=not args.no_show, in_band=args.in_band)
    if command == "rf" and args.rf_cmd == "explain":
        from cstool.wireless.rf_sim import run_rf_explain

        return run_rf_explain()
    if command == "web" and args.web_cmd == "fetch-js":
        from cstool.web.js_download import run_fetch_js

        return run_fetch_js(url=args.url, out_dir=args.out)
    if command == "web" and args.web_cmd == "headers":
        from cstool.web.headers import run_headers

        return run_headers(url=args.url)
    if command == "web" and args.web_cmd == "cert":
        from cstool.web.cert import run_cert

        return run_cert(host=args.host, port=args.port)
    if command == "web" and args.web_cmd == "robots":
        from cstool.web.robots import run_robots

        return run_robots(url=args.url, fetch_sitemaps=args.sitemaps)
    if command == "crypto" and args.crypto_cmd == "fernet-demo":
        from cstool.crypto.fernet_demo import run_fernet_demo

        return run_fernet_demo(message=args.message)
    if command == "crypto" and args.crypto_cmd == "encode":
        from cstool.crypto.encode import run_encode

        return run_encode(codec=args.codec, text=args.text, file=args.file, decode=args.decode)
    if command == "crypto" and args.crypto_cmd == "hash":
        from cstool.crypto.hashing import run_hash

        return run_hash(algo=args.algo, text=args.text, file=args.file)
    if command == "crypto" and args.crypto_cmd == "identify":
        from cstool.crypto.hashing import run_identify

        return run_identify(args.value)
    if command == "crypto" and args.crypto_cmd == "password-hash":
        from cstool.crypto.password_store import run_password_hash

        return run_password_hash(password=read_password(args.password), algo=args.algo)
    if command == "crypto" and args.crypto_cmd == "password-verify":
        from cstool.crypto.password_store import run_password_verify

        return run_password_verify(password=read_password(args.password), stored=args.stored)
    if command == "crypto" and args.crypto_cmd == "hmac":
        from cstool.crypto.hmac_demo import run_hmac

        return run_hmac(message=args.message, key=args.key, tamper=args.tamper)
    if command == "crypto" and args.crypto_cmd == "strength":
        from cstool.crypto.strength import run_strength

        return run_strength(read_password(args.password))
    if command == "crypto" and args.crypto_cmd == "jwt-decode":
        from cstool.crypto.jwt_decode import run_jwt_decode

        return run_jwt_decode(args.token)
    if command == "crypto" and args.crypto_cmd == "caesar":
        from cstool.crypto.classic import run_caesar

        return run_caesar(text=args.text, shift=args.shift, decode=args.decode)
    if command == "crypto" and args.crypto_cmd == "xor":
        from cstool.crypto.classic import run_xor

        return run_xor(text=args.text, hex_in=args.hex_in, key=args.key, decode=args.decode)
    if command == "crypto" and args.crypto_cmd == "checksum":
        from cstool.crypto.checksum import run_checksum

        return run_checksum(algo=args.algo, text=args.text, file=args.file)
    if command == "log" and args.log_cmd == "acl-sim":
        from cstool.logging_sim.ip_acl import run_acl_sim

        return run_acl_sim(count=args.count)
    if command == "log" and args.log_cmd == "parse":
        from cstool.logging_sim.parse import run_parse

        return run_parse(args.file)
    if command == "lab" and args.lab_cmd == "path-traversal":
        from cstool.labs.dispatch import run_path_traversal

        return run_path_traversal(lab=args.lab, url=args.url)
    if command == "lab" and args.lab_cmd == "catalog":
        from cstool.labs.catalog import run_catalog

        return run_catalog()
    if command == "lab" and args.lab_cmd == "open":
        from cstool.labs.catalog import run_open

        return run_open(topic_id=args.topic, browser=args.browser)
    if command == "forensics" and args.forensics_cmd == "file":
        from cstool.forensics.fileinfo import run_fileinfo

        return run_fileinfo(args.path)
    if command == "forensics" and args.forensics_cmd == "strings":
        from cstool.forensics.fileinfo import run_strings

        return run_strings(args.path, minimum=args.minimum)
    if command == "forensics" and args.forensics_cmd == "hexdump":
        from cstool.forensics.hexdump import run_hexdump

        return run_hexdump(args.path, offset=args.offset, length=args.length)
    if command == "forensics" and args.forensics_cmd == "magic":
        from cstool.forensics.hexdump import run_magic

        return run_magic(args.path)
    if command == "forensics" and args.forensics_cmd == "email":
        from cstool.forensics.email_headers import run_email_headers

        return run_email_headers(path=args.file, text=args.text)
    if command == "note" and args.note_cmd == "add":
        from cstool.notes.notebook import run_note_add

        return run_note_add(title=args.title, body=args.body, tag=args.tag)
    if command == "note" and args.note_cmd == "list":
        from cstool.notes.notebook import run_note_list

        return run_note_list()
    if command == "note" and args.note_cmd == "export":
        from cstool.notes.notebook import run_note_export

        return run_note_export(args.out)
    if command == "ref" and args.ref_cmd == "ports":
        from cstool.reference.ports import run_ports

        return run_ports(port=args.port)

    fail("unknown command")
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if not args.command:
            from cstool.menu import run_menu

            return run_menu()
        return dispatch(args)
    except KeyboardInterrupt:
        print()
        warn("interrupted")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
