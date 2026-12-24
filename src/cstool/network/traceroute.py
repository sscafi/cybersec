"""OS traceroute wrapper (tracert on Windows)."""

from __future__ import annotations

import shutil
import subprocess
import sys

from cstool.common.auth import remind_authorized
from cstool.common.output import fail, info


def run_traceroute(host: str, max_hops: int = 15) -> int:
    host = host.strip()
    if not host:
        fail("host is required")
        return 1
    if max_hops < 1 or max_hops > 30:
        fail("max hops must be 1–30")
        return 1
    remind_authorized()
    if sys.platform.startswith("win"):
        binary = shutil.which("tracert")
        cmd = [binary or "tracert", "-d", "-h", str(max_hops), "-w", "2000", host]
    else:
        binary = shutil.which("traceroute") or shutil.which("tracepath")
        if not binary:
            fail("traceroute/tracepath not found on PATH")
            return 1
        cmd = [binary, "-m", str(max_hops), host]
    info(" ".join(cmd))
    completed = subprocess.run(cmd, check=False)
    return int(completed.returncode)
