"""HMAC-SHA256 integrity demo: tampering fails verification."""

from __future__ import annotations

import hashlib
import hmac

from cstool.common.output import fail, info, ok, warn


def run_hmac(message: str, key: str, tamper: str | None = None) -> int:
    if not key:
        fail("key is required (classroom demo key, not a production secret)")
        return 1

    key_bytes = key.encode("utf-8")
    original = hmac.new(key_bytes, message.encode("utf-8"), hashlib.sha256).hexdigest()
    info("HMAC-SHA256 (local demo)")
    print(f"message: {message!r}")
    print(f"hmac:    {original}")

    changed = tamper if tamper is not None else message
    other = hmac.new(key_bytes, changed.encode("utf-8"), hashlib.sha256).hexdigest()
    same_message = changed == message
    verified = hmac.compare_digest(original, other)

    if not same_message:
        print(f"tamper:  {changed!r}")
        print(f"hmac:    {other}")

    if verified:
        ok("verify: tags match (message was not changed)")
    else:
        fail("verify: tags differ — integrity check caught the change")
        warn("Confidentiality is encryption. Integrity is HMAC (or a signature). They are not the same.")
    return 0
