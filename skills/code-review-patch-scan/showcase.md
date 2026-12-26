# Showcase — Review risks found in a patch before code review

Scans a unified diff and reports debug prints, secret-looking values, missing tests and lockfile drift.

```bash
python3 scripts/review_risk.py change.diff
```

```text
diff: 2 file(s), +6 -0, 5 finding(s)
[R007] HIGH   src/app.py: 1 hard-coded secret-looking assignment(s)
[R002] MEDIUM src/app.py: debug residue: print( in 1 added line(s)
[R004] MEDIUM diff: source files changed but no test file appears in the diff
[R003] LOW    src/app.py: 1 new TODO/FIXME/HACK comment(s)
[R005] LOW    package-lock.json: lockfile changed without its manifest
```
