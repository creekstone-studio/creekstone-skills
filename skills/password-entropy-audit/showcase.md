# Showcase — Weak passphrase flagged by length, dictionary and keyboard pattern

Entropy and weakness assessment with no network calls and no plaintext echoed; output shows rules only, the demo input is a well-known weak example.

```bash
printf '%s' '<demo passphrase>' | python3 scripts/password_audit.py --stdin
```

```text
grade=weak score=35 entropy=56.9bits length=11 classes=2
  [P001] length 11 < 12 characters
  [P002] matches a common weak password
  [P003] only 2 character class(es): lower, digit
  [P004] contains keyboard or alphabetical sequence
```
