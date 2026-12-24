"""Inspect a TLS certificate (issuer, SAN, expiry). Classroom fetch only."""

from __future__ import annotations

import socket
import ssl
from datetime import datetime, timezone
from urllib.parse import urlparse

from cstool.common.auth import remind_authorized
from cstool.common.output import fail, info, ok, warn


def _host_port(target: str, port: int | None) -> tuple[str, int]:
    text = target.strip()
    if "://" in text:
        parsed = urlparse(text)
        host = parsed.hostname or text
        default = 443
        if parsed.scheme == "http":
            default = 80
        return host, int(port or parsed.port or default)
    if ":" in text and text.count(":") == 1 and not text.startswith("["):
        host, _, port_s = text.partition(":")
        return host, int(port or port_s)
    return text, int(port or 443)


def run_cert(host: str, port: int | None = None) -> int:
    hostname, target_port = _host_port(host, port)
    if not hostname:
        fail("host is required")
        return 1
    remind_authorized("Only connect to hosts you are allowed to test.")
    info(f"TLS handshake {hostname}:{target_port}")

    def _handshake(ctx: ssl.SSLContext) -> tuple[str | None, tuple | None, bytes, dict | None]:
        with socket.create_connection((hostname, target_port), timeout=8) as sock:
            with ctx.wrap_socket(sock, server_hostname=hostname) as tls:
                return tls.version(), tls.cipher(), tls.getpeercert(binary_form=True), tls.getpeercert()

    verified = True
    try:
        protocol, cipher, der, dict_cert = _handshake(ssl.create_default_context())
    except ssl.SSLError as exc:
        warn(
            f"certificate did not verify ({exc}). "
            "Fetching the presented cert for class discussion — this is NOT a security bypass."
        )
        verified = False
        insecure = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        insecure.check_hostname = False
        insecure.verify_mode = ssl.CERT_NONE
        try:
            protocol, cipher, der, dict_cert = _handshake(insecure)
        except (ssl.SSLError, OSError) as inner:
            fail(f"TLS error: {inner}")
            return 1
    except OSError as exc:
        fail(f"connect failed: {exc}")
        return 1

    if verified:
        ok("chain verified with the local CA store")
    else:
        warn("chain NOT verified — treat names and dates below as 'what the server sent'")

    ok(f"protocol {protocol}  cipher {cipher[0] if cipher else '?'}")
    validity_ok = True
    try:
        from cryptography import x509
        from cryptography.hazmat.backends import default_backend

        cert = x509.load_der_x509_certificate(der, default_backend())
        subject = cert.subject.rfc4514_string()
        issuer = cert.issuer.rfc4514_string()
        not_before = getattr(cert, "not_valid_before_utc", None)
        not_after = getattr(cert, "not_valid_after_utc", None)
        if not_before is None:
            not_before = cert.not_valid_before.replace(tzinfo=timezone.utc)
        if not_after is None:
            not_after = cert.not_valid_after.replace(tzinfo=timezone.utc)
        print(f"  subject:    {subject}")
        print(f"  issuer:     {issuer}")
        print(f"  not before: {not_before.isoformat()}")
        print(f"  not after:  {not_after.isoformat()}")
        now = datetime.now(timezone.utc)
        if now > not_after:
            fail("certificate is expired")
            validity_ok = False
        elif now < not_before:
            fail("certificate is not yet valid")
            validity_ok = False
        else:
            days = (not_after - now).days
            ok(f"validity window includes now ({days} day(s) remaining)")
        try:
            san = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName)
            names = san.value.get_values_for_type(x509.DNSName)
            print("  SAN DNS:")
            for name in names:
                print(f"    {name}")
        except x509.ExtensionNotFound:
            warn("no Subject Alternative Name extension")
    except ImportError:
        warn("cryptography not installed — printing stdlib getpeercert() dict")
        print(dict_cert)
    except Exception as exc:  # parsing should not crash the lesson
        warn(f"could not parse with cryptography ({exc}); raw dict:")
        print(dict_cert)
    return 0 if validity_ok else 1
