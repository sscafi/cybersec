"""Environment check so the first 10 minutes of class are not spent on setup."""

from __future__ import annotations

import importlib
import platform
import shutil
import sys
from typing import Iterable

from cstool import __version__
from cstool.common.config import find_repo_root, load_config
from cstool.common.output import fail, info, ok, warn

_PACKAGES = (
    ("yaml", "pyyaml"),
    ("requests", "requests"),
    ("bs4", "beautifulsoup4"),
    ("cryptography", "cryptography"),
    ("numpy", "numpy"),
    ("matplotlib", "matplotlib"),
    ("scipy", "scipy"),
    ("dns", "dnspython"),
)


def _check_import(module: str, pip_name: str) -> bool:
    try:
        importlib.import_module(module)
    except ImportError:
        fail(f"missing Python package: {pip_name} (import {module})")
        return False
    ok(f"python package {pip_name}")
    return True


def _which(names: Iterable[str]) -> str | None:
    for name in names:
        path = shutil.which(name)
        if path:
            return path
    return None


def run_doctor() -> int:
    info(f"cstool {__version__} doctor")
    print(f"  python:  {sys.executable}")
    print(f"  version: {sys.version.split()[0]} ({platform.python_implementation()})")
    print(f"  os:      {platform.platform()}")

    root = find_repo_root()
    cfg_path = root / "config.yaml"
    ok(f"repo root: {root}")
    if cfg_path.is_file():
        ok(f"config: {cfg_path}")
        load_config(cfg_path)
    else:
        warn(f"config.yaml not found at {cfg_path} (built-in defaults will be used)")
        warn("If you installed a wheel and run from another folder, set CSTOOL_ROOT to the repo path.")

    missing = 0
    for module, pip_name in _PACKAGES:
        if not _check_import(module, pip_name):
            missing += 1

    legacy = root / "legacy"
    if legacy.is_dir():
        ok(f"legacy scripts: {legacy}")
    else:
        warn(f"legacy/ not found at {legacy}")

    cybersec_bin = _which(("cybersec",))
    if cybersec_bin:
        ok(f"console script cybersec: {cybersec_bin}")
    else:
        warn("cybersec is not on PATH — use python -m cstool, or activate the venv after pip install -e .")

    ping = _which(("ping",))
    traceroute = _which(("tracert", "traceroute"))
    netsh = _which(("netsh",))
    if ping:
        ok(f"ping: {ping}")
    else:
        warn("ping not on PATH (net ping will fail)")
    if traceroute:
        ok(f"traceroute: {traceroute}")
    else:
        warn("tracert/traceroute not on PATH (net traceroute will fail)")
    if sys.platform.startswith("win"):
        if netsh:
            ok(f"netsh: {netsh}")
        else:
            warn("netsh not on PATH (wifi scan needs it)")
        warn("Windows Wi-Fi listing often needs Location services (and sometimes admin).")
    else:
        info("wifi scan is a Windows netsh wrapper; skip it on this OS.")

    if missing:
        fail(f"{missing} package(s) missing — pip install -e . from the repo root")
        return 1
    ok("environment looks usable for class")
    return 0
