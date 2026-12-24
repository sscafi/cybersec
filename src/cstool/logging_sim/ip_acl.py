"""Simulate a tiny ACL map against random local IPs (not network capture)."""

from __future__ import annotations

import random
import time
from pathlib import Path

from cstool.common.config import load_config
from cstool.common.output import info, ok, warn


def run_acl_sim(count: int | None = None, sleep_seconds: float | None = None) -> int:
    cfg = load_config()
    iterations = int(cfg["defaults"]["acl_count"] if count is None else count)
    pause = float(cfg["defaults"]["acl_sleep_seconds"] if sleep_seconds is None else sleep_seconds)
    if iterations < 1:
        warn("count must be at least 1")
        return 1

    known_raw = cfg.get("acl", {}).get("known", {})
    known = {str(key): str(value) for key, value in known_raw.items()}

    log_dir = Path.cwd() / "logs"
    log_path = log_dir / "intrusion.log"

    info(
        f"ACL map simulation: {iterations} iteration(s), sleep {pause}s "
        f"({len(known)} known addresses). Ctrl+C to stop."
    )
    try:
        for index in range(iterations):
            incoming = f"192.168.1.{random.randint(1, 254)}"
            role = known.get(incoming)
            if role is None:
                log_dir.mkdir(parents=True, exist_ok=True)
                stamp = time.strftime("%Y-%m-%dT%H:%M:%S")
                with log_path.open("a", encoding="utf-8") as handle:
                    handle.write(f"{stamp} unknown_ip={incoming}\n")
                warn(f"{incoming} not in ACL map; appended to {log_path}")
            else:
                ok(f"{incoming} matched ACL role '{role}'")
            if index < iterations - 1 and pause > 0:
                time.sleep(pause)
    except KeyboardInterrupt:
        print()
        warn("ACL simulation stopped")
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(run_acl_sim())
