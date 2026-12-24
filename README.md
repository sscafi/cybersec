# Cybersec toolkit

Classroom CLI for **inspect, explain, and record**. Students get one install that
covers networking math, DNS, encoding, hashing, TLS/HTTP reading, tiny
forensics, a lab notebook, and a catalog of official Academy reading.

It is **not** Kali, not a pentest platform, and not a payload kit. Original
standalone scripts live under `legacy/` (moved, not rewritten). Path-traversal
labs are dispatched unchanged. There is no password cracker, no exploit engine,
and no XSS/SQLi generator.

**Authorized lab targets only.** Do not point network commands at systems you
do not own or do not have permission to test.

## Install

Python 3.9+ (Windows PowerShell):

```powershell
cd cybersec
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
cybersec doctor
```

If PowerShell blocks `Activate.ps1` (ExecutionPolicy), skip activation and run
the venv interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m cstool doctor
```

Then `cybersec --help` or `python -m cstool`. **No arguments** opens a
course-shaped menu (Foundations → Crypto → Network → Web → Recon → Labs → IR).

Editable install (`pip install -e .`) is the supported classroom path so
`config.yaml` and `legacy/` stay next to the code. If you run a plain wheel
from another folder, set `CSTOOL_ROOT` to the repo directory.

## What students actually run

### 1. Foundations

| Command | What it teaches |
| --- | --- |
| `cybersec doctor` | Python, packages, config, ping/tracert/netsh |
| `cybersec net subnet --cidr 192.168.1.0/24 --contains 192.168.1.50` | Network, broadcast, host range |
| `cybersec net dns --name example.com` | A/AAAA/MX/TXT/NS/CNAME (dnspython) |
| `cybersec net check` | TCP reachability — **not** “the network is safe” |
| `cybersec ref ports` / `--port 443` | Well-known ports table |

### 2. Crypto

| Command | What it teaches |
| --- | --- |
| `cybersec crypto encode --codec base64 --text hello` | Encoding ≠ encryption (`--decode` to reverse) |
| `cybersec crypto hash --algo sha256 --text hello` | Integrity hashes (file or text) |
| `cybersec crypto checksum --algo crc32 --text hello` | Error-detection checksum, **not** a crypto hash |
| `cybersec crypto caesar --text "Attack at dawn" --shift 3` | Classic cipher demo (`--decode` to reverse) |
| `cybersec crypto xor --text hello --key K` | Repeating-key XOR demo (hex out; `--decode --hex`) |
| `cybersec crypto identify --value …` | Heuristic format notes, not a cracker |
| `cybersec crypto fernet-demo --message "Hello, World!"` | Symmetric demo key (do not reuse) |
| `cybersec crypto password-hash --algo pbkdf2` | Salted storage; prompts hidden |
| `cybersec crypto password-verify --stored HASH` | Check a demo password against that string |
| `cybersec crypto hmac --message hello --key demo --tamper hallo` | Integrity vs confidentiality |
| `cybersec crypto jwt-decode --token eyJ…` | Decode only — **does not verify or forge** |
| `cybersec crypto strength` | Local complexity + tiny denylist |

### 3. Network

| Command | What it teaches |
| --- | --- |
| `cybersec scan banner --host HOST --ports 22,80,443` | First bytes on listed ports |
| `cybersec net ping --host HOST` | OS `ping` wrapper |
| `cybersec net traceroute --host HOST` | OS `tracert` / `traceroute` |
| `cybersec wifi scan` | Windows `netsh` WLAN list |
| `cybersec rf explain` / `rf simulate --no-show --in-band` | Sampling / Nyquist (no SDR) |

### 4. Web (defensive)

| Command | What it teaches |
| --- | --- |
| `cybersec web headers --url https://example.com` | Redirects, security headers, cookie flags |
| `cybersec web cert --host example.com` | Issuer, SAN, expiry |
| `cybersec web robots --url https://example.com --sitemaps` | robots.txt is **not** access control |
| `cybersec web fetch-js --url URL` | Linked `.js` download (authorized pages) |

### 5. Recon ethics

| Command | What it teaches |
| --- | --- |
| `cybersec recon subdomain --domain example.com --mode dns` | Tiny DNS label list |
| `cybersec recon subdomain --mode http --wordlist PATH` | “HTTP responded”, not “you own it” |
| `cybersec recon ct --domain example.com` | Public Certificate Transparency (assigned domains) |

HTTP subdomain mode **requires** `--wordlist`. This repo does not ship password
or subdomain dictionaries. See `wordlists/README.md`.

### 6. Labs

| Command | What it does |
| --- | --- |
| `cybersec lab catalog` | Objectives + official PortSwigger / OWASP links |
| `cybersec lab open --topic sql-injection` | One topic; `--browser` opens the official page |
| `cybersec lab path-traversal --lab 1 --url URL` | Subprocess the original script only |

SQLi, XSS, SSRF, and the rest stay **Academy-in-a-browser**. This CLI will not
grow payload generators.

### 7. IR / writeups

| Command | What it does |
| --- | --- |
| `cybersec forensics file --path FILE` | Size, timestamps, hashes |
| `cybersec forensics hexdump --path FILE` | Hex + ASCII dump (capped) |
| `cybersec forensics magic --path FILE` | Magic bytes vs extension |
| `cybersec forensics strings --path FILE` | Printable ASCII (capped) |
| `cybersec forensics email --file docs/samples/phish-demo.eml` | Local header parse (phishing literacy) |
| `cybersec log acl-sim --count 10` | Local ACL map vs random `192.168.1.x` |
| `cybersec log parse --file logs/intrusion.log` | Top talkers / status codes |
| `cybersec note add --title "Lab 1" --body "…"` | Markdown notes under `notes/` |
| `cybersec note list` / `note export --out writeup.md` | List / concatenate |

Defaults live in `config.yaml` (`notes_dir` is honored). Full mapping: [docs/Tools.md](docs/Tools.md).
Student worksheets: [docs/worksheets/README.md](docs/worksheets/README.md).

## Tests

```powershell
pip install -e ".[dev]"
python -m pytest
```

## What is not in the CLI (on purpose)

- `legacy/brute_force_enum.py` — itertools stub, not a password cracker.
- `legacy/misc/fetch_requests.js` — unrelated service-worker demo.
- Path-traversal **lab 3** is **syntax-broken** (`main():`) and is left as-is.
- No exploit engines, deauth, reverse shells, or credential stuffing.

## Credit

Scripts originated in [sscafi/cybersec](https://github.com/sscafi/cybersec)
(Saher Scafi). The RF simulator carries an MIT license notice in
`legacy/radio_freq_scanner.py` and `src/cstool/wireless/rf_sim.py`.

## Not this repo

`Versioning/` previously contained leftover documentation for a **WiFi Home
Imager** desktop app. Archived text:
[docs/stale_wifi_home_imager.md](docs/stale_wifi_home_imager.md).
