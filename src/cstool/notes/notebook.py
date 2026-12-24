"""Markdown lab notes so the CLI is where students record work."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

from cstool.common.config import find_repo_root, load_config
from cstool.common.output import fail, info, ok, warn


def notes_dir() -> Path:
    cfg = load_config()
    relative = str(cfg.get("notes_dir") or "notes").strip() or "notes"
    path = Path(relative)
    if path.is_absolute():
        return path
    return find_repo_root() / path


def _slug(title: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", title.strip()).strip("-").lower()
    return slug[:40] or "note"


def run_note_add(title: str, body: str = "", tag: str = "") -> int:
    title = title.strip()
    if not title:
        fail("title is required")
        return 1
    folder = notes_dir()
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    path = folder / f"{stamp}-{_slug(title)}.md"
    lines = [
        f"# {title}",
        "",
        f"- date: {datetime.now(timezone.utc).isoformat()}",
    ]
    if tag:
        lines.append(f"- tag: {tag.strip()}")
    lines.extend(["", body.strip(), ""])
    path.write_text("\n".join(lines), encoding="utf-8")
    ok(f"wrote {path}")
    return 0


def run_note_list() -> int:
    folder = notes_dir()
    if not folder.is_dir():
        warn(f"no notes yet ({folder})")
        return 0
    files = sorted(folder.glob("*.md"))
    if not files:
        warn("notes/ exists but has no markdown files")
        return 0
    info(f"{len(files)} note(s) in {folder}")
    for path in files:
        first = path.read_text(encoding="utf-8", errors="replace").splitlines()[:1]
        title = first[0].lstrip("# ").strip() if first else path.name
        print(f"  {path.name}  —  {title}")
    return 0


def run_note_export(out: Path) -> int:
    folder = notes_dir()
    files = sorted(folder.glob("*.md")) if folder.is_dir() else []
    if not files:
        fail("no notes to export")
        return 1
    chunks = [path.read_text(encoding="utf-8", errors="replace").rstrip() for path in files]
    text = "\n\n---\n\n".join(chunks) + "\n"
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    ok(f"exported {len(files)} note(s) -> {out}")
    return 0
