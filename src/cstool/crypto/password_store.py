"""How to store passwords: slow hashes + salt. Not a guesser."""

from __future__ import annotations

import hashlib
import os
import secrets

from cstool.common.output import fail, info, ok, warn

PBKDF2_ROUNDS = 260_000
SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1
DKLEN = 32


def _remind() -> None:
    warn("Do not type a real account password. This is a classroom storage demo.")


def hash_password(password: str, algo: str = "pbkdf2") -> str:
    salt = os.urandom(16)
    raw = password.encode("utf-8")
    algo = algo.lower()
    if algo == "pbkdf2":
        digest = hashlib.pbkdf2_hmac("sha256", raw, salt, PBKDF2_ROUNDS, dklen=DKLEN)
        return f"pbkdf2_sha256${PBKDF2_ROUNDS}${salt.hex()}${digest.hex()}"
    if algo == "scrypt":
        if not hasattr(hashlib, "scrypt"):
            raise ValueError("scrypt is not available in this Python build; use --algo pbkdf2")
        digest = hashlib.scrypt(
            raw, salt=salt, n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P, dklen=DKLEN
        )
        return f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${salt.hex()}${digest.hex()}"
    raise ValueError(f"unknown algo {algo!r} (pbkdf2 or scrypt)")


def verify_password(password: str, stored: str) -> bool:
    parts = stored.strip().split("$")
    raw = password.encode("utf-8")
    if parts[0] == "pbkdf2_sha256" and len(parts) == 4:
        rounds = int(parts[1])
        salt = bytes.fromhex(parts[2])
        expected = bytes.fromhex(parts[3])
        digest = hashlib.pbkdf2_hmac("sha256", raw, salt, rounds, dklen=len(expected))
        return secrets.compare_digest(digest, expected)
    if parts[0] == "scrypt" and len(parts) == 6:
        if not hasattr(hashlib, "scrypt"):
            raise ValueError("scrypt is not available in this Python build")
        n, r, p = int(parts[1]), int(parts[2]), int(parts[3])
        salt = bytes.fromhex(parts[4])
        expected = bytes.fromhex(parts[5])
        digest = hashlib.scrypt(raw, salt=salt, n=n, r=r, p=p, dklen=len(expected))
        return secrets.compare_digest(digest, expected)
    raise ValueError("unrecognized stored hash format")


def run_password_hash(password: str, algo: str = "pbkdf2") -> int:
    _remind()
    if not password:
        fail("empty password")
        return 1
    try:
        stored = hash_password(password, algo=algo)
    except ValueError as exc:
        fail(str(exc))
        return 1
    info(f"stored string ({algo}) — keep this, not the plaintext")
    print(stored)
    warn("Unsalted MD5/SHA-1 of a password is not storage. This string includes a random salt.")
    ok("hash generated locally")
    return 0


def run_password_verify(password: str, stored: str) -> int:
    _remind()
    try:
        matched = verify_password(password, stored)
    except (ValueError, TypeError) as exc:
        fail(str(exc))
        return 1
    if matched:
        ok("password matches stored string (compare_digest)")
        return 0
    fail("password does not match stored string")
    return 1
