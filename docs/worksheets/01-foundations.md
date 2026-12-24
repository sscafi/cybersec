# Worksheet 01 — Foundations

**Goal:** prove the toolkit runs, then do subnet and DNS math on paper *and* with the CLI.

Authorized classroom use only.

## 1. Setup

```powershell
python -m cstool doctor
```

Record: Python version, whether `config.yaml` was found, any missing packages.

## 2. Subnet

```powershell
python -m cstool net subnet --cidr 192.168.10.0/24 --contains 192.168.10.50
python -m cstool net subnet --cidr 10.0.0.0/8
```

Questions:

1. What is the broadcast address of `192.168.10.0/24`?
2. How many usable hosts does a `/24` have? A `/8`?
3. Why did the `/8` command return immediately? (Hint: the CLI computes first/last host; it does not list every address.)

## 3. DNS

Use a domain your instructor assigns (or `example.com` if allowed).

```powershell
python -m cstool net dns --name example.com --types A,AAAA,MX,NS
```

Questions:

1. Which record types answered?
2. What is the difference between an A record and an MX record?

## 4. Ports table

```powershell
python -m cstool ref ports --port 443
python -m cstool ref ports --port 23
```

Question: why is Telnet (23) called out as insecure?

## Writeup

```powershell
python -m cstool note add --title "Week 1 foundations" --body "paste observations" --tag week1
```
