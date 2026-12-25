# Showcase — Two hard-coded credentials caught before commit

Matches are shown redacted so the report itself does not leak the secret.

```bash
python3 scripts/scan_secrets.py <dir>
```

```text
scanned 1 files, 2 finding(s): high=1 medium=0 low=1
  [HIGH] aws-access-key /var/folders/jq/j9xlcx890737rv4c5jrbwb2r0000gn/T/creekstone-showcase-o_hmr4d9/secrets/config.env:1  AKIA...LE
  [LOW] generic-assignment /var/folders/jq/j9xlcx890737rv4c5jrbwb2r0000gn/T/creekstone-showcase-o_hmr4d9/secrets/config.env:2  pass...4'
```
