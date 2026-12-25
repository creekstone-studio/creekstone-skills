# Showcase — Locked express version violates the declared range

Runs before npm ci so lockfile drift fails early without installing anything.

```bash
python3 scripts/lockfile_audit.py --root <project>
```

```text
declared=2 locked=2 lockfileVersion=3
locked version outside declared range:
  - {'name': 'express', 'spec': '4.18.2', 'locked': ['5.0.0']}
```
