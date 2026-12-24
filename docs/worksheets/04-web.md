# Worksheet 04 — Web (defensive inspect)

**Goal:** read what a site *sends back* — status, headers, cookies, certificates.

Fetch only URLs you are allowed to request. `example.com` is fine for a dry run.

## 1. Headers

```powershell
python -m cstool web headers --url https://example.com
```

Questions:

1. Which security headers were missing?
2. Why is “missing CSP” a discussion prompt, not automatic proof of a bug?

## 2. Certificate

```powershell
python -m cstool web cert --host example.com
```

Record: subject, issuer, not-after date, SAN names.

Question: if the local CA store cannot verify the chain, what did the CLI still show, and why is that labeled unverified?

## 3. robots.txt

```powershell
python -m cstool web robots --url https://example.com
```

Question: if a path is listed in `Disallow`, is it access-controlled?

## Writeup

`note add --title "Week 4 web inspect"`
