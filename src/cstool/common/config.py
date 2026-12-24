"""Load config.yaml from the repo root (or CSTOOL_CONFIG)."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml

_DEFAULTS: dict[str, Any] = {
    "defaults": {
        "dns_timeout": 3.0,
        "http_timeout": 5.0,
        "banner_timeout": 2.0,
        "banner_ports": [80, 443, 22, 21],
        "acl_sleep_seconds": 1.0,
        "acl_count": 10,
        "max_threads": 16,
    },
    "network_check": {"host": "8.8.8.8", "port": 53},
    "acl": {
        "known": {
            "192.168.1.100": "admin",
            "192.168.1.101": "user",
            "192.168.1.102": "guest",
            "192.168.1.103": "device",
        }
    },
    "labs": {
        "warning": "Authorized lab targets only (e.g. PortSwigger Academy).",
        "legacy_dir": "legacy",
    },
    "notes_dir": "notes",
}


def find_repo_root() -> Path:
    env = os.environ.get("CSTOOL_ROOT")
    if env:
        candidate = Path(env).expanduser().resolve()
        if candidate.is_dir():
            return candidate

    starts = [Path.cwd().resolve(), Path(__file__).resolve()]
    seen: set[Path] = set()
    for start in starts:
        for candidate in [start, *start.parents]:
            if candidate in seen:
                continue
            seen.add(candidate)
            if (candidate / "config.yaml").is_file() or (candidate / "pyproject.toml").is_file():
                return candidate
    return Path.cwd().resolve()


def _merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config(path: Path | None = None) -> dict[str, Any]:
    config_path = path
    if config_path is None:
        env = os.environ.get("CSTOOL_CONFIG")
        config_path = Path(env).expanduser() if env else find_repo_root() / "config.yaml"

    data: dict[str, Any] = {}
    if config_path.is_file():
        loaded = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
        if isinstance(loaded, dict):
            data = loaded
    return _merge(_DEFAULTS, data)
