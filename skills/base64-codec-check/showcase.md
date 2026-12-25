# Showcase — Non-canonical trailing bits caught under strict validation

Base64, URL-safe and Hex codec with canonical padding and UTF-8 checks.

```bash
python3 scripts/base64_codec.py --decode 'aGVsbG9=' --strict
```

```text
hello

[B004] non-canonical trailing bits in encoded text
```
