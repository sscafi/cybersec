# Tools index

CLI: `cybersec` (after `pip install -e .`) or `python -m cstool`.
No arguments → course-shaped interactive menu.

## Foundations

| CLI | Role | Source |
| --- | --- | --- |
| `doctor` | Packages, config, ping/tracert/netsh | new |
| `net subnet` | CIDR math (`ipaddress`); host range computed, not enumerated | new |
| `net dns` | Record lookup / reverse IP | new (dnspython; socket fallback) |
| `net check [--host --port]` | TCP connect; **reachability**, not "safe" | `legacy/import_socket.py` |
| `ref ports [--port]` | Well-known ports table | new |

## Crypto

| CLI | Role | Source |
| --- | --- | --- |
| `crypto encode` | base64 / hex / url / rot13 | new |
| `crypto hash` | md5 / sha1 / sha256 / sha512 | new |
| `crypto checksum` | CRC32 / Adler-32; not a cryptographic hash | new |
| `crypto caesar` / `crypto xor` | Classic teaching ciphers; not encryption | new |
| `crypto identify` | Heuristic format notes | new |
| `crypto fernet-demo` | Generate key, encrypt, decrypt | `legacy/from_cryptography.py` |
| `crypto password-hash` / `password-verify` | Salted pbkdf2/scrypt | new |
| `crypto hmac` | HMAC-SHA256 + tamper | new |
| `crypto jwt-decode` | Header/payload only; no verify/forge | new |
| `crypto strength` | Complexity + tiny denylist | new |

## Network / wireless

| CLI | Role | Source |
| --- | --- | --- |
| `scan banner --host --ports` | TCP connect + first 1024 bytes | `legacy/grab_banner.py` |
| `net ping` / `net traceroute` | OS wrappers | new |
| `wifi scan` | `netsh wlan show network mode=Bssid` | `legacy/wif_scan.py` |
| `rf explain` | Nyquist / sampling lesson | new |
| `rf simulate [--in-band] [--no-show]` | Synthetic RF; original tones are above Nyquist | `legacy/radio_freq_scanner.py` |

## Web (defensive)

| CLI | Role | Source |
| --- | --- | --- |
| `web headers` | Status, redirects, security headers, cookies | new |
| `web cert` | TLS cert inspect | new |
| `web robots [--sitemaps]` | robots.txt + capped sitemap list | new |
| `web fetch-js` | Download `.js` from `<script src>` | `legacy/js_lib_download.py` |

## Recon ethics

| CLI | Role | Source |
| --- | --- | --- |
| `recon subdomain --mode dns` | `gethostbyname` per label; one NXDOMAIN does not abort | `legacy/subdomain_enum.py`, `legacy/subdom_enum.py` |
| `recon subdomain --mode http --wordlist PATH` | HTTP GET; "HTTP responded", not ownership | `legacy/subenum.py` |
| `recon ct --domain` | crt.sh Certificate Transparency names (capped) | new |

## Labs

| CLI | Role | Source |
| --- | --- | --- |
| `lab catalog` / `lab open --topic` | Objectives + official reading; no payloads | new |
| `lab path-traversal --lab N --url URL` | Subprocess only; lab 3 refused as syntax-broken | `legacy/path_traversal_lab*.py` |

High-level only: path-traversal files were written against PortSwigger-style
exercises. Payload strings are not merged or rewritten. Lab 4 was never present.

## IR / writeups

| CLI | Role | Source |
| --- | --- | --- |
| `forensics file` / `strings` / `hexdump` / `magic` | Hashes, ASCII strings, hex dump, magic vs extension | new |
| `forensics email --file` | Local `.eml` header parse (From vs Reply-To) | new |
| `log acl-sim [--count]` | Random `192.168.1.x` vs ACL map; `logs/intrusion.log` | `legacy/IP_adress_phising.py` (**not phishing**) |
| `log parse --file` | ACL sim or combined access-log summary | new |
| `note add` / `list` / `export` | Markdown notebook under `notes_dir` from config (default `notes/`) | new |

## Not wired

| Legacy file | Why |
| --- | --- |
| `legacy/brute_force_enum.py` | Prints candidate strings. Not a login attacker. Omitted on purpose. |
| `legacy/misc/fetch_requests.js` | Browser service-worker cache demo. |

Worksheets for each unit: [worksheets/README.md](worksheets/README.md).

Use only on labs you are assigned or otherwise allowed to test.
