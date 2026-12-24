"""CIDR / subnet math (stdlib ipaddress). Host range is computed, not enumerated."""

from __future__ import annotations

import ipaddress

from cstool.common.output import fail, info, ok


def host_range(
    network: ipaddress.IPv4Network | ipaddress.IPv6Network,
) -> tuple[ipaddress.IPv4Address | ipaddress.IPv6Address | None, ipaddress.IPv4Address | ipaddress.IPv6Address | None, int]:
    """Return (first_host, last_host, usable_count) without listing every address."""
    if network.num_addresses == 1:
        addr = network.network_address
        return addr, addr, 1

    if network.version == 4:
        if network.prefixlen == 31:
            # RFC 3021: both addresses are usable on a point-to-point link.
            return network.network_address, network.broadcast_address, 2
        first = network.network_address + 1
        last = network.broadcast_address - 1
        usable = network.num_addresses - 2
        return first, last, usable

    # IPv6: hosts() skips the subnet-router anycast (network address) and includes the last address.
    if network.prefixlen == 127:
        return network.network_address, network.network_address + 1, 2
    first = network.network_address + 1
    last = network.broadcast_address
    usable = network.num_addresses - 1
    return first, last, usable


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

    first, last, usable = host_range(network)
    if first is not None and last is not None:
        print(f"  first host:  {first}")
        print(f"  last host:   {last}")
        print(f"  usable:      {usable}")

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
