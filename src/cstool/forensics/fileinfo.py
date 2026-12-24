"""File metadata, hashes, and printable strings (local files only)."""

from __future__ import annotations

import hashlib
import re
import stat
from datetime import datetime, timezone
from pathlib import Path

from cstool.common.output import fail, info, ok, warn

STRING_CAP = 200
HASH_ALGOS = ("md5", "sha1", "sha256")


def run_fileinfo(path: Path) -> int:
    target = Path(path)
    if not target.is_file():
        fail(f"not a file: {target}")
        return 1
    try:
        st = target.stat()
    except OSError as exc:
        fail(str(exc))
        return 1

    info(str(target.resolve()))
    print(f"  size:     {st.st_size} bytes")
    print(f"  mode:     {stat.filemode(st.st_mode)}")
    print(f"  modified: {_ts(st.st_mtime)}")
    if hasattr(st, "st_ctime"):
        print(f"  created/metadata: {_ts(st.st_ctime)}")

    try:
        data = target.read_bytes()
    except OSError as exc:
        fail(str(exc))
        return 1
    for algo in HASH_ALGOS:
        print(f"  {algo}: {hashlib.new(algo, data).hexdigest()}")
    ok("hashes are for integrity / matching known files, not 'this file is malware'")
    return 0


def run_strings(path: Path, minimum: int = 4) -> int:
    target = Path(path)
    if not target.is_file():
        fail(f"not a file: {target}")
        return 1
    if minimum < 3 or minimum > 32:
        fail("minimum string length must be 3–32")
        return 1
    try:
        data = target.read_bytes()
    except OSError as exc:
        fail(str(exc))
        return 1

    pattern = re.compile(rb"[ -~]{" + str(minimum).encode("ascii") + rb",}")
    found = [m.group().decode("ascii") for m in pattern.finditer(data)]
    shown = found[:STRING_CAP]
    info(f"{len(found)} ASCII string(s) >= {minimum} chars; showing {len(shown)} (cap {STRING_CAP})")
    for item in shown:
        print(item)
    if len(found) > STRING_CAP:
        warn("truncated — pipe a dedicated strings tool for full dumps")
    return 0


def _ts(epoch: float) -> str:
    return datetime.fromtimestamp(epoch, tz=timezone.utc).isoformat()
