"""Classroom encoding round-trips (not encryption)."""

from __future__ import annotations

import base64
import codecs
from pathlib import Path
from urllib.parse import quote, unquote

from cstool.common.output import fail, info, ok, warn

CODECS = ("base64", "hex", "url", "rot13")


def _load_text(text: str | None, file: Path | None) -> tuple[bytes, str]:
    if file is not None:
        data = file.read_bytes()
        return data, data.decode("utf-8", errors="replace")
    raw = (text or "").encode("utf-8")
    return raw, text or ""


def run_encode(codec: str, text: str | None, file: Path | None, decode: bool) -> int:
    codec = codec.lower().strip()
    if codec not in CODECS:
        fail(f"unknown codec {codec!r}; choose from {', '.join(CODECS)}")
        return 1
    if (text is None) == (file is None):
        fail("provide exactly one of --text or --file")
        return 1

    try:
        data, as_text = _load_text(text, file)
    except OSError as exc:
        fail(str(exc))
        return 1

    info(f"{'decode' if decode else 'encode'} codec={codec}")
    try:
        if codec == "base64":
            if decode:
                result = base64.b64decode(as_text.strip(), validate=False)
                print(result.decode("utf-8", errors="replace"))
            else:
                print(base64.b64encode(data).decode("ascii"))
        elif codec == "hex":
            if decode:
                cleaned = as_text.strip().replace(" ", "").replace("0x", "")
                result = bytes.fromhex(cleaned)
                print(result.decode("utf-8", errors="replace"))
            else:
                print(data.hex())
        elif codec == "url":
            if decode:
                print(unquote(as_text))
            else:
                print(quote(as_text, safe=""))
        else:  # rot13
            if file is not None and b"\x00" in data:
                fail("rot13 is for text, not binary files")
                return 1
            print(codecs.decode(as_text, "rot_13"))
    except (ValueError, UnicodeError) as exc:
        fail(f"could not {('decode' if decode else 'encode')}: {exc}")
        return 1

    warn("Encoding is not encryption. Anyone who sees this can reverse it.")
    ok("done")
    return 0
