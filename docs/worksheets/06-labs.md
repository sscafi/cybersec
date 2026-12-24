# Worksheet 06 — Labs

**Goal:** read the objective, do Academy labs in a browser, use this CLI only as a catalog / dispatcher.

Authorized PortSwigger-style labs only.

## 1. Catalog

```powershell
python -m cstool lab catalog
python -m cstool lab open --topic sql-injection
python -m cstool lab open --topic xss
```

For each topic, write the *defense* in one sentence (parameterized queries, output encoding, …).

## 2. Path traversal dispatch (instructor-assigned URL)

```powershell
python -m cstool lab path-traversal --lab 1 --url YOUR_LAB_URL
```

Notes:

- The CLI subprocesses the original script. It does not add payloads.
- Lab 3 is syntax-broken on purpose (left as-is). Record that the CLI refuses to run it.
- SQLi / XSS / SSRF stay on Academy in a browser. This toolkit will not grow payload generators.

## Writeup

`note add --title "Week 6 labs" --body "objective + defense + lab URL"`
