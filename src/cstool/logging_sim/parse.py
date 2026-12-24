"""Parse local logs: ACL sim format or a common combined access log."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from cstool.common.output import fail, info, ok, warn

COMBINED = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[[^\]]+\] "(?P<method>\S+)\s+(?P<path>\S+)[^"]*" (?P<status>\d{3})'
)
ACL = re.compile(r"unknown_ip=(?P<ip>\S+)")
TOP = 10


def run_parse(path: Path) -> int:
    target = Path(path)
    if not target.is_file():
        fail(f"not a file: {target}")
        return 1
    try:
        lines = target.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        fail(str(exc))
        return 1

    info(f"{target} — {len(lines)} line(s)")
    acl_ips: list[str] = []
    combined = []
    for line in lines:
        acl = ACL.search(line)
        if acl:
            acl_ips.append(acl.group("ip"))
            continue
        row = COMBINED.search(line)
        if row:
            combined.append(row.groupdict())

    if acl_ips:
        ok("detected ACL / intrusion.log style")
        counts = Counter(acl_ips)
        print(f"  unknown-IP events: {len(acl_ips)}")
        print(f"  unique IPs: {len(counts)}")
        print("  top:")
        for ip, n in counts.most_common(TOP):
            print(f"    {n:5}  {ip}")
        return 0

    if combined:
        ok("detected combined / common access-log style")
        statuses = Counter(row["status"] for row in combined)
        paths = Counter(row["path"] for row in combined)
        ips = Counter(row["ip"] for row in combined)
        print(f"  requests parsed: {len(combined)}")
        print("  status codes:")
        for status, n in statuses.most_common():
            print(f"    {status}  {n}")
        print("  top paths:")
        for path_s, n in paths.most_common(TOP):
            print(f"    {n:5}  {path_s}")
        print("  top talkers:")
        for ip, n in ips.most_common(TOP):
            print(f"    {n:5}  {ip}")
        return 0

    warn("no ACL or combined-log lines matched; showing a raw preview")
    for line in lines[:20]:
        print(f"  {line}")
    if len(lines) > 20:
        info(f"... {len(lines) - 20} more line(s)")
    return 0
