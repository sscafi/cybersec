"""Local, offline tests for classroom helpers. No network, no lab dispatch."""

from __future__ import annotations

import ipaddress
import time
from pathlib import Path

import pytest

from cstool.cli import build_parser, main
from cstool.crypto.hashing import run_hash, run_identify
from cstool.crypto.jwt_decode import run_jwt_decode
from cstool.crypto.password_store import hash_password, verify_password
from cstool.labs.catalog import run_catalog, run_open
from cstool.network.subnet import host_range, run_subnet
from cstool.notes.notebook import notes_dir, run_note_add, run_note_export, run_note_list
from cstool.reference.ports import run_ports


def test_parser_help_lists_core_commands() -> None:
    parser = build_parser()
    help_text = parser.format_help()
    for name in ("doctor", "crypto", "net", "lab", "note", "forensics"):
        assert name in help_text


def test_cli_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    assert "0.2.1" in out


def test_subnet_slash8_does_not_enumerate() -> None:
    network = ipaddress.ip_network("10.0.0.0/8")
    started = time.perf_counter()
    first, last, usable = host_range(network)
    elapsed = time.perf_counter() - started
    assert str(first) == "10.0.0.1"
    assert str(last) == "10.255.255.254"
    assert usable == 16_777_214
    assert elapsed < 0.5


def test_subnet_slash24_cli(capsys: pytest.CaptureFixture[str]) -> None:
    code = run_subnet(cidr="192.168.1.0/24", ip=None, mask=None, contains="192.168.1.50")
    assert code == 0
    out = capsys.readouterr().out
    assert "192.168.1.1" in out
    assert "192.168.1.254" in out
    assert "is in" in out


def test_subnet_slash31_and_slash32() -> None:
    first, last, usable = host_range(ipaddress.ip_network("192.0.2.0/31"))
    assert str(first) == "192.0.2.0"
    assert str(last) == "192.0.2.1"
    assert usable == 2
    first, last, usable = host_range(ipaddress.ip_network("192.0.2.9/32"))
    assert str(first) == "192.0.2.9"
    assert usable == 1


def test_hash_sha256(capsys: pytest.CaptureFixture[str]) -> None:
    assert run_hash(algo="sha256", text="hello", file=None) == 0
    out = capsys.readouterr().out
    assert "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824" in out


def test_identify_md5_hex(capsys: pytest.CaptureFixture[str]) -> None:
    assert run_identify("5d41402abc4b2a76b9719d911017c592") == 0
    out = capsys.readouterr().out
    assert "MD5" in out


def test_ports_443(capsys: pytest.CaptureFixture[str]) -> None:
    assert run_ports(443) == 0
    assert "HTTPS" in capsys.readouterr().out


def test_lab_catalog_and_open(capsys: pytest.CaptureFixture[str]) -> None:
    assert run_catalog() == 0
    assert "sql-injection" in capsys.readouterr().out
    assert run_open("sql-injection", browser=False) == 0
    assert "parameterized" in capsys.readouterr().out.lower()


def test_jwt_decode(capsys: pytest.CaptureFixture[str]) -> None:
    token = "eyJhbGciOiJub25lIn0.eyJzdWIiOiJzdHVkZW50In0."
    assert run_jwt_decode(token) == 0
    out = capsys.readouterr().out
    assert "student" in out
    assert "will not forge" in out


def test_password_hash_verify_roundtrip() -> None:
    stored = hash_password("classroom-demo", algo="pbkdf2")
    assert stored.startswith("pbkdf2_sha256$")
    assert verify_password("classroom-demo", stored) is True
    assert verify_password("wrong", stored) is False


def test_notes_dir_from_config(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CSTOOL_ROOT", str(tmp_path))
    (tmp_path / "config.yaml").write_text("notes_dir: class-notes\n", encoding="utf-8")
    assert notes_dir() == tmp_path / "class-notes"


def test_note_add_list_export(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("CSTOOL_ROOT", str(tmp_path))
    (tmp_path / "config.yaml").write_text("notes_dir: notes\n", encoding="utf-8")
    assert run_note_add("Lab 1", body="observed DNS", tag="week1") == 0
    assert run_note_list() == 0
    out = tmp_path / "writeup.md"
    assert run_note_export(out) == 0
    text = out.read_text(encoding="utf-8")
    assert "Lab 1" in text
    assert "observed DNS" in text
