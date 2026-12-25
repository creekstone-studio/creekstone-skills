# Showcase — Non-conforming commit header rejected

Conventional Commits checks for message files, stdin or read-only git log.

```bash
python3 scripts/commit_lint.py msg.txt
```

```text
message: Updated stuff.
  [C001] missing Conventional Commits header 'type: subject'
```
