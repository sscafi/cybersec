"""Consistent console prefixes."""

from __future__ import annotations


def ok(message: str) -> None:
    print(f"[+] {message}")


def fail(message: str) -> None:
    print(f"[-] {message}")


def warn(message: str) -> None:
    print(f"[!] {message}")


def info(message: str) -> None:
    print(f"[*] {message}")
