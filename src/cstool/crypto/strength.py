"""Local password-complexity demo. Not a cracker and not a 'this is safe' verdict."""

from __future__ import annotations

import math
import string

from cstool.common.output import fail, info, ok, warn

# Tiny teaching denylist — infamous examples, not a cracking dictionary.
_DENY = frozenset(
    {
        "password",
        "password1",
        "password123",
        "123456",
        "12345678",
        "qwerty",
        "admin",
        "letmein",
        "welcome",
        "monkey",
        "dragon",
        "abc123",
        "iloveyou",
        "passw0rd",
    }
)


def _charset_size(password: str) -> tuple[int, list[str]]:
    classes: list[str] = []
    size = 0
    if any(c.islower() for c in password):
        classes.append("lowercase")
        size += 26
    if any(c.isupper() for c in password):
        classes.append("uppercase")
        size += 26
    if any(c.isdigit() for c in password):
        classes.append("digits")
        size += 10
    if any(c in string.punctuation for c in password):
        classes.append("punctuation")
        size += len(string.punctuation)
    if any(c.isspace() for c in password):
        classes.append("space")
        size += 1
    extra = {c for c in password if not c.isalnum() and c not in string.punctuation and not c.isspace()}
    if extra:
        classes.append("other")
        size += max(len(extra), 1)
    return max(size, 1), classes


def run_strength(password: str) -> int:
    warn("Local complexity check only. Never paste a real password. This does not guess passwords.")
    if not password:
        fail("empty password")
        return 1

    size, classes = _charset_size(password)
    bits = len(password) * math.log2(size) if password else 0
    info(f"length {len(password)}, classes: {', '.join(classes) or 'none'}")
    print(f"naive entropy estimate: {bits:.1f} bits  (alphabet size {size})")

    lowered = password.lower()
    if lowered in _DENY:
        fail("this string is on a tiny classroom denylist of infamous passwords")
    if password.isdigit():
        warn("digits only — very small alphabet")
    if len(password) < 8:
        warn("shorter than 8 characters — treat as a teaching example, not a policy")

    if bits < 28 or lowered in _DENY:
        fail("verdict: too weak to bother defending (complexity demo failed)")
        return 1
    if bits < 50:
        warn("verdict: better, still not something to reuse. Use a password manager + long random.")
        return 0
    ok("verdict: looks complex on paper. That is not the same as 'safe' (reuse, phishing, malware).")
    return 0
