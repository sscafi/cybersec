"""CIDR / subnet math (stdlib ipaddress)."""

from __future__ import annotations

import ipaddress

from cstool.common.output import fail, info, ok


def run_subnet(cidr: str | None, ip: str | None, mask: str | None, contains: str | None) -> int:
    try:
        network = _network(cidr, ip, mask)
    except ValueError as exc:
        fail(str(exc))
        return 1

    info(f"network {network}")
    print(f"  version:     IPv{network.version}")
    print(f"  network:     {network.network_address}")
    print(f"  broadcast:   {network.broadcast_address}")
    print(f"  netmask:     {network.netmask}")
    print(f"  wildcard:    {network.hostmask}")
    print(f"  prefix:      /{network.prefixlen}")
    print(f"  num addresses: {network.num_addresses}")
    if network.num_addresses >= 2 and not network.prefixlen == (32 if network.version == 4 else 128):
        hosts = list(network.hosts())
        if hosts:
            print(f"  first host:  {hosts[0]}")
            print(f"  last host:   {hosts[-1]}")
            print(f"  usable:      {len(hosts)}")
    if contains:
        try:
            addr = ipaddress.ip_address(contains.strip())
        except ValueError as exc:
            fail(f"invalid --contains address: {exc}")
            return 1
        inside = addr in network
        if inside:
            ok(f"{addr} is in {network}")
        else:
            fail(f"{addr} is not in {network}")
            return 1
    return 0


def _network(cidr: str | None, ip: str | None, mask: str | None) -> ipaddress.IPv4Network | ipaddress.IPv6Network:
    if cidr:
        return ipaddress.ip_network(cidr.strip(), strict=False)
    if ip and mask:
        packed = f"{ip.strip()}/{mask.strip()}"
        return ipaddress.ip_network(packed, strict=False)
    if ip and "/" in ip:
        return ipaddress.ip_network(ip.strip(), strict=False)
    raise ValueError("provide --cidr (e.g. 192.168.1.0/24) or --ip and --mask")
