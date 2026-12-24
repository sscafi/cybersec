"""Well-known ports — names and one-line teaching notes, not a scanner."""

from __future__ import annotations

from cstool.common.output import fail, info, ok

PORTS: dict[int, tuple[str, str]] = {
    20: ("FTP-data", "Legacy file-transfer data channel (cleartext)."),
    21: ("FTP", "Legacy file-transfer control (cleartext credentials)."),
    22: ("SSH", "Encrypted remote shell / file copy."),
    23: ("Telnet", "Cleartext remote shell — insecure."),
    25: ("SMTP", "Mail transfer between servers."),
    53: ("DNS", "Name resolution (UDP/TCP)."),
    67: ("DHCP", "IPv4 address assignment (server)."),
    80: ("HTTP", "Unencrypted web."),
    110: ("POP3", "Legacy mail retrieval (often cleartext)."),
    123: ("NTP", "Time sync — important for logs and TLS."),
    143: ("IMAP", "Mail access (often cleartext unless IMAPS)."),
    161: ("SNMP", "Device management; community strings are not passwords you want on the internet."),
    389: ("LDAP", "Directory queries (use LDAPS/StartTLS in real deployments)."),
    443: ("HTTPS", "HTTP over TLS."),
    445: ("SMB", "Windows file/printer sharing."),
    465: ("SMTPS", "SMTP over TLS (legacy implicit TLS)."),
    587: ("SMTP-submission", "Mail submission from clients."),
    993: ("IMAPS", "IMAP over TLS."),
    995: ("POP3S", "POP3 over TLS."),
    1433: ("MSSQL", "Microsoft SQL Server."),
    1521: ("Oracle", "Oracle database listener."),
    2049: ("NFS", "UNIX network file system."),
    3306: ("MySQL/MariaDB", "Popular open-source database."),
    3389: ("RDP", "Windows remote desktop."),
    5432: ("PostgreSQL", "Open-source database."),
    5900: ("VNC", "Remote desktop (often weakly authenticated)."),
    6379: ("Redis", "In-memory store — bind to localhost in class labs."),
    8080: ("HTTP-alt", "Common app/dev HTTP port."),
    8443: ("HTTPS-alt", "Common alt TLS port."),
    27017: ("MongoDB", "Document database."),
}


def run_ports(port: int | None = None) -> int:
    if port is not None:
        row = PORTS.get(port)
        if row is None:
            fail(f"port {port} is not in this classroom table (not 'unknown to the universe')")
            print("Add a note in your writeup from IANA / the service banner instead.")
            return 1
        name, note = row
        ok(f"{port}/tcp  {name}")
        print(f"  {note}")
        return 0

    info(f"{len(PORTS)} well-known ports (teaching table)")
    print(f"{'PORT':<8}{'SERVICE':<18}NOTE")
    for number in sorted(PORTS):
        name, note = PORTS[number]
        print(f"{number:<8}{name:<18}{note}")
    return 0
