# Showcase — Deterministic code review risk report for a unified diff

Flags sensitive paths, deletion-heavy hunks, dangerous literals and missing tests with a merge checklist.

```bash
python3 scripts/diff_risk.py change.diff
```

```text
Code review risk: HIGH (score 16, 2 files, +3/-3)
  [HIGH] R001 .env.production: Sensitive or high-impact path changed
  [HIGH] R005 .env.production: Potentially dangerous literal added
  [HIGH] R005 src/app.py: Potentially dangerous literal added
  [LOW] R008 <diff>: Code changed without any test file in the diff
Review checklist:
  - Verify every sensitive-path change with the code owner before merging
  - Confirm dangerous literals are intentional, not leaked credentials or unsafe sinks
  - Add or update tests covering the new behavior
```
