"""OS ping wrapper (does not craft raw packets)."""

from __future__ import annotations

import subprocess
import sys

from cstool.common.auth import remind_authorized
from cstool.common.output import fail, info


def run_ping(host: str, count: int = 4) -> int:
    host = host.strip()
    if not host:
        fail("host is required")
        return 1
    if count < 1 or count > 20:
        fail("count must be 1–20")
        return 1
    remind_authorized()
    if sys.platform.startswith("win"):
        cmd = ["ping", "-n", str(count), "-w", "2000", host]
    else:
        cmd = ["ping", "-c", str(count), "-W", "2", host]
    info(" ".join(cmd))
    completed = subprocess.run(cmd, check=False)
    return int(completed.returncode)
