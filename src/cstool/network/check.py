"""TCP reachability check (not a 'safe network' verdict)."""

from __future__ import annotations

import socket

from cstool.common.auth import remind_authorized
from cstool.common.config import load_config
from cstool.common.net import tcp_connect
from cstool.common.output import fail, info, ok


def run_check(host: str | None = None, port: int | None = None, timeout: float = 5.0) -> int:
    cfg = load_config()
    target_host = host or str(cfg["network_check"]["host"])
    target_port = int(port if port is not None else cfg["network_check"]["port"])

    remind_authorized("This is a TCP reachability probe, not a scan of someone else's network.")
    info(f"trying TCP connect to {target_host}:{target_port} (timeout={timeout}s)")
    sock = None
    try:
        sock = tcp_connect(target_host, target_port, timeout)
    except socket.error as exc:
        fail(
            f"unreachable: TCP connect to {target_host}:{target_port} failed ({exc}). "
            "This only means this probe did not complete; it is not a security assessment."
        )
        return 1
    finally:
        if sock is not None:
            sock.close()

    ok(
        f"reachable: TCP connect to {target_host}:{target_port} succeeded. "
        "This is connectivity, not a 'safe network' check."
    )
    return 0
