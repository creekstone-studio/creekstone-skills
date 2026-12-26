# Showcase — Missing rounds, blank items and interviewer disagreement

Shows which candidates have incomplete or inconsistent scorecards before the debrief.

```bash
python3 scripts/scorecard_audit.py scorecards.csv
```

```text
! A: rounds [1, 2, 3], spread 2.0, flags ['INCOMPLETE_SCORECARDS']
! B: rounds [1], spread 0.0, flags ['MISSING_ROUNDS']
! C: rounds [1, 2, 3], spread 3.0, flags ['DISAGREEMENT']
```
