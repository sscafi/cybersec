# Worksheet 03 — Network

**Goal:** connectivity vs path vs “what is listening,” plus a sampling lesson.

Only probe hosts you own or are assigned.

## 1. Reachability

```powershell
python -m cstool net check
python -m cstool net ping --host 8.8.8.8 --count 3
```

Question: if ping works, does that mean the network is “safe”?

## 2. Path

```powershell
python -m cstool net traceroute --host example.com --max-hops 8
```

Record the first three hops. What does a timeout hop (`*`) mean?

## 3. Banner (listed ports only)

Use a lab host your instructor names. Example shape:

```powershell
python -m cstool scan banner --host HOST --ports 22,80,443
```

Question: what did the service send first? What did it *not* tell you?

## 4. RF simulation (no radio)

```powershell
python -m cstool rf explain
python -m cstool rf simulate --no-show --in-band
```

Questions:

1. What is Nyquist for `fs=2.048e6`?
2. Why do the original 50–150 MHz tones fail to show as peaks?

## Writeup

`note add --title "Week 3 network"`
