"""Windows netsh WLAN listing (read-only)."""

from __future__ import annotations

import subprocess
import sys

from cstool.common.output import fail, info, ok, warn


def run_wifi_scan() -> int:
    if sys.platform != "win32":
        fail("WiFi scan uses Windows netsh and is not available on this OS.")
        return 1

    info("running: netsh wlan show network mode=Bssid")
    try:
        result = subprocess.run(
            ["netsh", "wlan", "show", "network", "mode=Bssid"],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except FileNotFoundError:
        fail("netsh was not found. This command requires Windows.")
        return 1
    except subprocess.TimeoutExpired:
        fail("netsh timed out")
        return 1

    stdout = (result.stdout or "").strip()
    stderr = (result.stderr or "").strip()
    if stdout:
        print(stdout)
    if stderr:
        warn(stderr)
    if result.returncode != 0:
        fail(f"netsh exited with {result.returncode}")
        return result.returncode
    ok("netsh completed")
    return 0
