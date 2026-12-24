# Wordlists

This toolkit does **not** ship password lists or large subdomain dictionaries.

## HTTP subdomain mode

`python -m cstool recon subdomain --mode http` requires `--wordlist PATH`.

Create your own file with **one subdomain label per line**, for example:

```
www
mail
ftp
admin
```

Lines that are empty or start with `#` are ignored.

DNS mode (`--mode dns`) uses those four names by default if you omit `--wordlist`.
