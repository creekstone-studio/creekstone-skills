# Showcase — Two hard-coded credentials caught before commit

Matches are shown redacted so the report itself does not leak the secret.

```bash
python3 scripts/scan_secrets.py <dir>
```

```text
scanned 1 files, 2 finding(s): high=1 medium=0 low=1
  [HIGH] aws-access-key <demo>/secrets/config.env:1  AKIA...LE
  [LOW] generic-assignment <demo>/secrets/config.env:2  pass...4'
```
