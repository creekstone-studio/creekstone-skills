# Showcase — One complete bug report and one missing evidence

Scores each report and lists the fields missing before diagnosing bugs.

```bash
python3 scripts/diagnosis_evidence.py bugs.json
```

```text
BUG-101  score=100  ready
BUG-102  score= 38  needs-info
  [E001] HIGH   no reproduction flag
  [E005] MEDIUM environment is missing
  [E006] MEDIUM product version or commit is missing
  [E007] MEDIUM no logs, stack trace or error output attached
  [E008] LOW    severity is missing
  [E010] HIGH   marked as not reproducible; ask for a failing input or recording before diagnosing
  [E011] LOW    only 1 reproduction step(s); fewer than 3 is rarely reproducible
  [E012] LOW    title is too short to identify the symptom
```
