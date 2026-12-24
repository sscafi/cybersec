"""Run unmodified legacy path-traversal lab scripts via subprocess.

Payload strings stay in the original files. This module does not rewrite them.
Authorized PortSwigger-style labs only.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from cstool.common.config import find_repo_root, load_config
from cstool.common.output import fail, info, warn

LAB_FILES = {
    1: "path_traversal_lab1.py",
    2: "path_traveral_lab2.py",  # original filename typo preserved
    3: "path_traversal_lab3.py",
    5: "path_traversal_lab5.py",
    6: "path_traversal_lab6.py",
}


def _legacy_dir(cfg: dict) -> Path:
    relative = cfg.get("labs", {}).get("legacy_dir", "legacy")
    return find_repo_root() / relative


def _syntax_error(path: Path) -> str | None:
    try:
        source = path.read_text(encoding="utf-8")
        compile(source, str(path), "exec")
    except SyntaxError as exc:
        return f"{exc.msg} at line {exc.lineno}"
    except OSError as exc:
        return str(exc)
    return None


def print_lab_warning(cfg: dict | None = None) -> None:
    cfg = cfg if cfg is not None else load_config()
    extra = cfg.get("labs", {}).get("warning", "")
    print("=" * 64)
    print("AUTHORIZED LAB TARGETS ONLY")
    if extra:
        print(extra)
    print("Do not point this at systems you are not allowed to test.")
    print("The CLI only subprocesses the original script with the same URL argv.")
    print("=" * 64)


def run_path_traversal(lab: int, url: str) -> int:
    cfg = load_config()
    print_lab_warning(cfg)

    script_name = LAB_FILES.get(lab)
    if script_name is None:
        fail(f"no path-traversal lab {lab}. Available: {sorted(LAB_FILES)}")
        return 1

    script = _legacy_dir(cfg) / script_name
    if not script.is_file():
        fail(f"legacy script missing: {script}")
        return 1

    problem = _syntax_error(script)
    if problem:
        fail(
            f"legacy lab {lab} ({script.name}) is syntax-broken ({problem}). "
            "Left unchanged; not running. Do not expect a patched payload."
        )
        return 1

    url = url.strip()
    if not url:
        fail("url is required")
        return 1

    info(f"subprocess: {sys.executable} {script} {url}")
    completed = subprocess.run([sys.executable, str(script), url], check=False)
    return int(completed.returncode)
