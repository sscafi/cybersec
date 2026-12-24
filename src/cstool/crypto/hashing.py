"""Local hash helpers for integrity demos (not password cracking)."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from cstool.common.output import fail, info, ok, warn

ALGOS = ("md5", "sha1", "sha256", "sha512")

# Heuristic labels only — many formats collide (e.g. MD5 vs NTLM).
_HEX = {
    32: "32 hex chars — often MD5 (also NTLM). Not unique; do not treat as proof.",
    40: "40 hex chars — often SHA-1.",
    64: "64 hex chars — often SHA-256.",
    96: "96 hex chars — often SHA-384.",
    128: "128 hex chars — often SHA-512.",
}


def _digest(algo: str, data: bytes) -> str:
    return hashlib.new(algo, data).hexdigest()


def run_hash(algo: str, text: str | None, file: Path | None) -> int:
    algo = algo.lower().strip()
    if algo not in ALGOS:
        fail(f"unknown algo {algo!r}; choose from {', '.join(ALGOS)}")
        return 1
    if (text is None) == (file is None):
        fail("provide exactly one of --text or --file")
        return 1

    try:
        data = file.read_bytes() if file is not None else (text or "").encode("utf-8")
    except OSError as exc:
        fail(str(exc))
        return 1

    digest = _digest(algo, data)
    info(f"{algo} ({len(data)} byte(s))")
    print(digest)
    if algo in {"md5", "sha1"}:
        warn(f"{algo} is broken for security. Still appears in logs and CTFs; prefer SHA-256 for integrity.")
    ok("hash computed locally")
    return 0


def run_identify(value: str) -> int:
    text = value.strip()
    if not text:
        fail("empty value")
        return 1

    info("heuristic only — this is not a cracker and not a guarantee")
    hits = 0

    if text.count(".") == 2 and all(text.split(".")):
        print("Looks like a JWT (three base64url parts). Decode with: crypto jwt-decode")
        print("This toolkit does not forge or 'bypass' tokens.")
        hits += 1

    if text.startswith(("$2a$", "$2b$", "$2y$")):
        print("Looks like bcrypt.")
        hits += 1
    if text.startswith("$argon2"):
        print("Looks like Argon2.")
        hits += 1
    if text.startswith("pbkdf2_sha256$"):
        print("Looks like this toolkit's pbkdf2_sha256 storage string.")
        hits += 1
    if text.startswith("scrypt$"):
        print("Looks like this toolkit's scrypt storage string.")
        hits += 1
    if text.startswith("gAAAAA"):
        print("Looks like a Fernet token (cryptography).")
        hits += 1

    hex_body = text.lower()
    if re.fullmatch(r"[0-9a-f]+", hex_body):
        note = _HEX.get(len(hex_body))
        if note:
            print(note)
            hits += 1
        else:
            print(f"{len(hex_body)} hex chars — no common textbook length.")
            hits += 1
    elif re.fullmatch(r"[A-Za-z0-9+/]+=*", text) and len(text) % 4 == 0 and len(text) >= 8:
        print("Could be Base64. Try: crypto encode --codec base64 --decode --text ...")
        hits += 1

    if hits == 0:
        warn("no common classroom pattern matched")
        return 0
    ok(f"{hits} heuristic note(s)")
    return 0
