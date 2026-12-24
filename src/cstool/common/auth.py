"""Short authorized-use reminders for network-facing commands."""

from __future__ import annotations

import getpass

from cstool.common.output import warn


def remind_authorized(detail: str | None = None) -> None:
    warn("Authorized classroom / lab targets only — systems you own or are assigned.")
    if detail:
        warn(detail)


def read_password(explicit: str | None = None) -> str:
    if explicit is not None:
        return explicit
    return getpass.getpass("password (hidden, do not use a real one): ")
