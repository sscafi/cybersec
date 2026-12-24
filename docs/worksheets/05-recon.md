# Worksheet 05 — Recon ethics

**Goal:** names can be discovered from DNS and public certificate logs. Discovery is not permission.

Only query domains you own or are assigned.

## 1. Tiny DNS labels

```powershell
python -m cstool recon subdomain --domain example.com --mode dns
```

Question: why does one NXDOMAIN *not* abort the rest of the list?

## 2. HTTP mode needs *your* wordlist

The repo does not ship dictionaries.

```powershell
python -m cstool recon subdomain --domain example.com --mode http --wordlist PATH
```

Question: the CLI prints “HTTP responded.” Why is that not the same as “you own this name”?

## 3. Certificate Transparency

```powershell
python -m cstool recon ct --domain example.com
```

Questions:

1. What does a name in CT actually prove?
2. Why cap the result list in a classroom tool?

## Writeup

`note add --title "Week 5 recon ethics"`
