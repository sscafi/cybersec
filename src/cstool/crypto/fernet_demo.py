"""Fernet generate / encrypt / decrypt demo (not for protecting real secrets)."""

from __future__ import annotations

from cstool.common.output import fail, info, ok, warn


def run_fernet_demo(message: str = "Hello, World!") -> int:
    try:
        from cryptography.fernet import Fernet
    except ImportError as exc:
        fail(f"Fernet demo requires the cryptography package ({exc})")
        return 1

    key = Fernet.generate_key()
    fernet = Fernet(key)
    plaintext = message.encode("utf-8")
    encrypted = fernet.encrypt(plaintext)
    decrypted = fernet.decrypt(encrypted)

    info("Fernet symmetric demo (local only)")
    print("Original message:", plaintext)
    print("Encrypted message:", encrypted)
    print("Decrypted message:", decrypted)
    print("Key (hex/url-safe):", key.decode("ascii"))
    warn(
        "This key was generated for a classroom demo. Do not reuse it. "
        "Do not paste real secrets into this command."
    )
    ok("encrypt/decrypt round-trip succeeded")
    return 0
