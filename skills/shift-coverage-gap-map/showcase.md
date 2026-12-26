# Showcase — One understaffed shift and a short rest between two shifts

Maps headcount gaps per shift and checks minimum rest for each employee.

```bash
python3 scripts/coverage_gap.py roster.csv
```

```text
! 2026-12-26 S1: 08:00-16:00 need 5 have 4 gap 1 UNDERSTAFFED
  2026-12-26 S2: 16:00-23:59 need 3 have 3 gap 0
  2026-12-26 S3: 22:00-06:00 need 2 have 2 gap 0
REST Ann: REST_TOO_SHORT between S1 and S3 (6.0h)
```
