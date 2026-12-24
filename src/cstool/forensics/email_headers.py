"""Parse local email headers for phishing literacy. Does not fetch mailboxes."""

from __future__ import annotations

from email import policy
from email.parser import BytesParser, Parser
from pathlib import Path

from cstool.common.output import fail, info, ok, warn

INTERESTING = (
    "From",
    "Reply-To",
    "Return-Path",
    "To",
    "Subject",
    "Date",
    "Message-ID",
    "Received",
    "Authentication-Results",
    "Received-SPF",
    "DKIM-Signature",
    "ARC-Authentication-Results",
)


def _load_message(path: Path | None, text: str | None):
    if (path is None) == (text is None):
        raise ValueError("provide exactly one of --file or --text")
    if path is not None:
        raw = path.read_bytes()
        return BytesParser(policy=policy.default).parsebytes(raw)
    return Parser(policy=policy.default).parsestr(text or "")


def run_email_headers(path: Path | None, text: str | None) -> int:
    warn("Local header reading only. Do not paste other people's mail without permission.")
    try:
        if path is not None and not Path(path).is_file():
            fail(f"not a file: {path}")
            return 1
        message = _load_message(Path(path) if path is not None else None, text)
    except ValueError as exc:
        fail(str(exc))
        return 1
    except OSError as exc:
        fail(str(exc))
        return 1

    info("selected headers (display From is not proof of who sent the mail)")
    found = 0
    for name in INTERESTING:
        values = message.get_all(name, failobj=[])
        if not values:
            continue
        found += 1
        for value in values:
            rendered = str(value).replace("\n", " ").strip()
            print(f"{name}: {rendered}")

    from_hdr = str(message.get("From", "") or "")
    reply = str(message.get("Reply-To", "") or "")
    return_path = str(message.get("Return-Path", "") or "")
    if reply and from_hdr and reply.strip() != from_hdr.strip():
        warn("Reply-To differs from From — a common phishing tell. Still not proof by itself.")
    if return_path and from_hdr and return_path.strip("<> ") not in from_hdr:
        warn("Return-Path does not obviously match From — discuss envelope vs header From.")

    if not message.get("Authentication-Results") and not message.get("Received-SPF"):
        warn("no Authentication-Results / Received-SPF in this sample — many teaching .eml files omit them")

    if found == 0:
        fail("no recognizable headers — is this an email file?")
        return 1
    ok(f"printed {found} header name(s). This is reading, not a spam verdict.")
    return 0
