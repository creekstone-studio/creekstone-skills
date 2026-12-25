# Showcase — Pick the highest version satisfying a caret range

npm-style range evaluation plus prerelease opt-in rules, with no package manager installed.

```bash
python3 scripts/semver_check.py --versions 1.2.0 1.9.3 2.0.0 --range '^1.2.0'
```

```text
range=^1.2.0 candidates=3 matched=2 highest=1.9.3
  - 1.2.0
  - 1.9.3
```
