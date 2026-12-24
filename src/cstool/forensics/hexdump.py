"""Hex dump and magic-byte vs extension check (local files only)."""

from __future__ import annotations

from pathlib import Path

from cstool.common.output import fail, info, ok, warn

DUMP_CAP = 512

# (magic prefix, label, typical extensions)
MAGICS: list[tuple[bytes, str, tuple[str, ...]]] = [
    (b"\x89PNG\r\n\x1a\n", "PNG image", (".png",)),
    (b"\xff\xd8\xff", "JPEG image", (".jpg", ".jpeg")),
    (b"GIF87a", "GIF image", (".gif",)),
    (b"GIF89a", "GIF image", (".gif",)),
    (b"%PDF", "PDF document", (".pdf",)),
    (b"PK\x03\x04", "ZIP / Office Open XML / JAR", (".zip", ".docx", ".xlsx", ".pptx", ".jar")),
    (b"\x7fELF", "ELF executable", (".elf", ".so", "")),
    (b"MZ", "PE / DOS executable", (".exe", ".dll", ".sys")),
    (b"\x1f\x8b", "gzip", (".gz", ".tgz")),
    (b"RIFF", "RIFF container (WAV/AVI/WEBP)", (".wav", ".avi", ".webp")),
    (b"\x00\x00\x01\x00", "ICO icon", (".ico",)),
]


def run_hexdump(path: Path, offset: int = 0, length: int = DUMP_CAP) -> int:
    target = Path(path)
    if not target.is_file():
        fail(f"not a file: {target}")
        return 1
    if offset < 0:
        fail("offset must be >= 0")
        return 1
    if length < 1 or length > 4096:
        fail("length must be 1–4096 (classroom cap)")
        return 1
    try:
        data = target.read_bytes()
    except OSError as exc:
        fail(str(exc))
        return 1

    chunk = data[offset : offset + length]
    info(f"{target}  size={len(data)}  showing {len(chunk)} byte(s) from offset {offset}")
    if not chunk:
        warn("nothing to show at that offset")
        return 0
    for row_start in range(0, len(chunk), 16):
        row = chunk[row_start : row_start + 16]
        hex_part = " ".join(f"{b:02x}" for b in row)
        ascii_part = "".join(chr(b) if 32 <= b < 127 else "." for b in row)
        print(f"{offset + row_start:08x}  {hex_part:<47}  {ascii_part}")
    if offset + len(chunk) < len(data):
        warn(f"truncated — {len(data) - offset - len(chunk)} byte(s) remain; raise --length (max 4096)")
    return 0


def sniff_magic(data: bytes) -> tuple[str, tuple[str, ...]] | None:
    for prefix, label, extensions in MAGICS:
        if data.startswith(prefix):
            return label, extensions
    return None


def run_magic(path: Path) -> int:
    target = Path(path)
    if not target.is_file():
        fail(f"not a file: {target}")
        return 1
    try:
        data = target.read_bytes()[:16]
    except OSError as exc:
        fail(str(exc))
        return 1

    suffix = target.suffix.lower()
    info(f"{target.name}  extension={suffix or '(none)'}  first bytes={data[:8].hex()}")
    hit = sniff_magic(data)
    if hit is None:
        warn("no classroom magic matched — that is common for text and unknown formats")
        return 0

    label, extensions = hit
    ok(f"magic says: {label}")
    if suffix and suffix not in extensions and extensions != ("",):
        warn(
            f"extension {suffix!r} does not match typical names for {label} "
            f"({', '.join(e for e in extensions if e) or 'no extension'}). "
            "Renaming a file does not change its bytes."
        )
        return 0
    if suffix:
        ok(f"extension {suffix} is consistent with {label}")
    return 0
