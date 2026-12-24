"""Decode a JWT header and payload. Does not verify or forge signatures."""

from __future__ import annotations

import base64
import json

from cstool.common.output import fail, info, ok, warn


def _b64url_decode(part: str) -> bytes:
    padding = "=" * (-len(part) % 4)
    return base64.urlsafe_b64decode(part + padding)


def run_jwt_decode(token: str) -> int:
    token = token.strip()
    if token.lower().startswith("bearer "):
        token = token[7:].strip()
    parts = token.split(".")
    if len(parts) != 3:
        fail(f"expected three dot-separated parts, got {len(parts)}")
        return 1

    info("JWT decode (no signature verification)")
    warn("Anyone can decode a JWT. Decode ≠ authenticate. This tool will not forge tokens.")
    try:
        header = json.loads(_b64url_decode(parts[0]))
        payload = json.loads(_b64url_decode(parts[1]))
    except (ValueError, json.JSONDecodeError) as exc:
        fail(f"could not decode header/payload: {exc}")
        return 1

    print("header:")
    print(json.dumps(header, indent=2, sort_keys=True))
    print("payload:")
    print(json.dumps(payload, indent=2, sort_keys=True))
    print(f"signature bytes (unverified): {len(parts[2])} base64url chars")
    ok("decoded locally")
    return 0
