# Worksheet 02 — Crypto and encoding

**Goal:** separate encoding, checksums, classic ciphers, and real password storage.

Never type a real account password. Use classroom demo strings only.

## 1. Encoding is not encryption

```powershell
python -m cstool crypto encode --codec base64 --text hello
python -m cstool crypto encode --codec base64 --decode --text aGVsbG8=
```

Question: if anyone can reverse Base64, what is it *for*?

## 2. Hashes vs checksums

```powershell
python -m cstool crypto hash --algo sha256 --text hello
python -m cstool crypto checksum --algo crc32 --text hello
```

Questions:

1. Which one is meant to detect accidental file corruption?
2. Why is CRC32 a bad password hash?

## 3. Caesar and XOR (teaching ciphers)

```powershell
python -m cstool crypto caesar --text "Attack at dawn" --shift 3
python -m cstool crypto xor --text hello --key K
```

Questions:

1. How would you recover Caesar without the shift? (frequency / brute 25 shifts)
2. Why is a short repeating XOR key weak?

## 4. Password storage

```powershell
python -m cstool crypto password-hash --password demo --algo pbkdf2
```

Copy the `pbkdf2_sha256$...` line, then:

```powershell
python -m cstool crypto password-verify --password demo --stored PASTE_HASH_HERE
```

Question: why does the stored string include a salt?

## 5. HMAC tamper

```powershell
python -m cstool crypto hmac --message hello --key demo --tamper hallo
```

Question: did confidentiality fail, or integrity?

## Writeup

Record commands + answers with `note add`.
