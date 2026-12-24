"""CRC32 / Adler-32 checksums — error detection, not cryptographic hashes."""

from __future__ import annotations

import zlib
from pathlib import Path

from cstool.common.output import fail, info, ok, warn

ALGOS = ("crc32", "adler32")


def run_checksum(algo: str, text: str | None, file: Path | None) -> int:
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

    if algo == "crc32":
        value = zlib.crc32(data) & 0xFFFFFFFF
    else:
        value = zlib.adler32(data) & 0xFFFFFFFF

    info(f"{algo} ({len(data)} byte(s))")
    print(f"{value:08x}")
    warn(
        f"{algo} detects accidental corruption. It is not a cryptographic hash "
        "and must not be used for passwords or integrity against an attacker."
    )
    ok("checksum computed locally")
    return 0
