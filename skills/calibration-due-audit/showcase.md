# Showcase — Overdue, due-soon and missing-date instruments on one list

Sorts instruments by due date and flags overdue, soon-due and incomplete rows.

```bash
python3 scripts/calibration_due.py instruments.csv --as-of 2026-12-26
```

```text
as of 2026-12-26: overdue 1, due soon 1
! G2 balance: OVERDUE due 2026-01-01
! G1 micrometer: DUE_SOON due 2027-01-01
! G3 scale: MISSING_DATE
```
