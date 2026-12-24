"""Reading list + local lab dispatch index. No payloads, no exploit engines."""

from __future__ import annotations

import webbrowser

from cstool.common.output import fail, info, ok, warn

TOPICS: list[dict[str, str]] = [
    {
        "id": "path-traversal",
        "title": "Directory traversal",
        "objective": "User-controlled paths can reach files outside the intended directory. Apps should canonicalize and allow-list.",
        "url": "https://portswigger.net/web-security/file-path-traversal",
        "local": "cybersec lab path-traversal --lab 1 --url URL",
    },
    {
        "id": "sql-injection",
        "title": "SQL injection",
        "objective": "Untrusted input concatenated into queries can change the query's meaning. Use parameterized queries.",
        "url": "https://portswigger.net/web-security/sql-injection",
        "local": "Use PortSwigger Academy in a browser. This CLI does not ship SQLi payloads.",
    },
    {
        "id": "xss",
        "title": "Cross-site scripting",
        "objective": "Untrusted HTML/JS in a page runs as the victim. Encode output and use a tight CSP.",
        "url": "https://portswigger.net/web-security/cross-site-scripting",
        "local": "Academy labs in a browser — no XSS payload generator here.",
    },
    {
        "id": "ssrf",
        "title": "Server-side request forgery",
        "objective": "The server fetches a URL the attacker influences. Allow-list destinations; block link-local/metadata IPs.",
        "url": "https://portswigger.net/web-security/ssrf",
        "local": "Academy labs in a browser.",
    },
    {
        "id": "access-control",
        "title": "Access control",
        "objective": "Broken access control is IDOR, forced browsing, and missing server-side checks — not 'hidden buttons'.",
        "url": "https://portswigger.net/web-security/access-control",
        "local": "Academy labs in a browser.",
    },
    {
        "id": "auth",
        "title": "Authentication",
        "objective": "Password storage, session handling, MFA. Guessing attacks belong on assigned labs only.",
        "url": "https://portswigger.net/web-security/authentication",
        "local": "crypto password-hash / strength in this toolkit; Academy for web auth labs.",
    },
    {
        "id": "csrf",
        "title": "Cross-site request forgery",
        "objective": "A third-party page causes the browser to send a victim's cookies. SameSite + anti-CSRF tokens.",
        "url": "https://portswigger.net/web-security/csrf",
        "local": "Academy labs in a browser.",
    },
    {
        "id": "xxe",
        "title": "XML external entities",
        "objective": "XML parsers that honor external entities can disclose files or cause SSRF. Disable DTDs.",
        "url": "https://portswigger.net/web-security/xxe",
        "local": "Academy labs in a browser.",
    },
    {
        "id": "jwt",
        "title": "JWT (reading)",
        "objective": "Decode vs verify. This toolkit only decodes. Forgery labs stay on Academy.",
        "url": "https://portswigger.net/web-security/jwt",
        "local": "cybersec crypto jwt-decode --token ...",
    },
    {
        "id": "file-upload",
        "title": "File upload",
        "objective": "Uploaded files must be type-checked, stored outside the web root, and never executed as code.",
        "url": "https://portswigger.net/web-security/file-upload",
        "local": "Academy labs in a browser.",
    },
    {
        "id": "info-disclosure",
        "title": "Information disclosure",
        "objective": "Verbose errors, backups, and comments leak internals. Log carefully; don't ship debug to prod.",
        "url": "https://portswigger.net/web-security/information-disclosure",
        "local": "web headers / cert / robots in this toolkit.",
    },
    {
        "id": "owasp-top-10",
        "title": "OWASP Top 10",
        "objective": "Shared language for web risk. Read it; don't treat it as a checklist to 'hack'.",
        "url": "https://owasp.org/www-project-top-ten/",
        "local": "Course reading.",
    },
]


def run_catalog() -> int:
    info("Lab catalog — learning objectives and official reading. No exploit engines.")
    warn("Authorized Academy / assigned labs only.")
    print(f"{'ID':<18}{'TITLE':<28}OBJECTIVE")
    for topic in TOPICS:
        objective = topic["objective"]
        if len(objective) > 70:
            objective = objective[:67] + "..."
        print(f"{topic['id']:<18}{topic['title']:<28}{objective}")
    print()
    info("Details: cybersec lab open --topic ID")
    info("Local dispatch exists only for path-traversal (legacy scripts, unchanged).")
    return 0


def run_open(topic_id: str, browser: bool = False) -> int:
    key = topic_id.strip().lower()
    topic = next((row for row in TOPICS if row["id"] == key), None)
    if topic is None:
        fail(f"unknown topic {topic_id!r}. Try: lab catalog")
        return 1
    ok(topic["title"])
    print(f"  objective: {topic['objective']}")
    print(f"  reading:   {topic['url']}")
    print(f"  local:     {topic['local']}")
    if browser:
        webbrowser.open(topic["url"])
        info("opened the official page in your default browser")
    return 0
