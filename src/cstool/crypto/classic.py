"""Caesar and repeating-XOR classroom demos. Encoding/obfuscation, not real crypto."""

from __future__ import annotations

from cstool.common.output import fail, info, ok, warn


def caesar_shift(text: str, shift: int) -> str:
    shift %= 26
    out: list[str] = []
    for char in text:
        if "a" <= char <= "z":
            out.append(chr((ord(char) - 97 + shift) % 26 + 97))
        elif "A" <= char <= "Z":
            out.append(chr((ord(char) - 65 + shift) % 26 + 65))
        else:
            out.append(char)
    return "".join(out)


def xor_bytes(data: bytes, key: bytes) -> bytes:
    if not key:
        raise ValueError("key must not be empty")
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


def run_caesar(text: str, shift: int, decode: bool) -> int:
    if text is None or text == "":
        fail("text is required")
        return 1
    applied = -shift if decode else shift
    info(f"Caesar {'decode' if decode else 'encode'} shift={shift}")
    print(caesar_shift(text, applied))
    warn("Caesar is a teaching cipher. Frequency analysis breaks it. It is not encryption.")
    ok("done")
    return 0


def run_xor(text: str | None, hex_in: str | None, key: str, decode: bool) -> int:
    if not key:
        fail("key is required")
        return 1
    key_bytes = key.encode("utf-8")
    try:
        if decode:
            if not hex_in:
                fail("decode expects --hex (output of a previous xor encode)")
                return 1
            data = bytes.fromhex(hex_in.strip().replace(" ", ""))
            plain = xor_bytes(data, key_bytes)
            info("XOR decode (repeating key)")
            print(plain.decode("utf-8", errors="replace"))
        else:
            if text is None:
                fail("encode expects --text")
                return 1
            mixed = xor_bytes(text.encode("utf-8"), key_bytes)
            info("XOR encode (repeating key) — hex output")
            print(mixed.hex())
    except ValueError as exc:
        fail(str(exc))
        return 1
    warn("Repeating-key XOR is a classroom demo. A short reused key is not encryption.")
    ok("done")
    return 0
