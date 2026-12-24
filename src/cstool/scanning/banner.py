"""Connect to a host:port and print whatever the service sends first."""

from __future__ import annotations

import socket

from cstool.common.auth import remind_authorized
from cstool.common.config import load_config
from cstool.common.net import tcp_connect
from cstool.common.output import fail, info, ok, warn


def parse_ports(text: str) -> list[int]:
    ports: list[int] = []
    for part in text.split(","):
        piece = part.strip()
        if not piece:
            continue
        try:
            port = int(piece)
        except ValueError as exc:
            raise ValueError(f"invalid port: {piece}") from exc
        if not 1 <= port <= 65535:
            raise ValueError(f"port out of range: {port}")
        ports.append(port)
    if not ports:
        raise ValueError("no ports given")
    return ports


def grab_banner(host: str, port: int, timeout: float) -> str | None:
    sock = None
    try:
        sock = tcp_connect(host, port, timeout)
        data = sock.recv(1024)
    except socket.error as exc:
        fail(f"{host}:{port} — {exc}")
        return None
    finally:
        if sock is not None:
            sock.close()

    if not data:
        warn(f"{host}:{port} connected but sent no banner")
        return ""
    text = data.decode("utf-8", errors="replace")
    ok(f"banner {host}:{port} — {text!r}")
    return text


def run_banner(host: str, ports: list[int] | None = None, timeout: float | None = None) -> int:
    cfg = load_config()
    if ports is None:
        ports = [int(p) for p in cfg["defaults"]["banner_ports"]]
    if timeout is None:
        timeout = float(cfg["defaults"]["banner_timeout"])

    host = host.strip()
    if not host:
        fail("host is required")
        return 1

    remind_authorized("Banner grab connects to the ports you list. Lab / owned hosts only.")
    info(f"banner grab {host} ports={ports} timeout={timeout}s")
    for port in ports:
        grab_banner(host, port, timeout)
    return 0
