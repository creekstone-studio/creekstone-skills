# Showcase — Out-of-limit cook reading, an 8-hour gap and one silent control point

Checks CCP logs against limits and required monitoring intervals.

```bash
python3 scripts/ccp_gap.py ccps.csv logs.csv
```

```text
CCPs 2, logs 3, out-of-limit 1, gaps 1, missing 1
VIOLATION CCP1 cook at 2026-12-26 12:00:00: 85.0 (above limit [70.0, 80.0])
GAP CCP1 cook: 2026-12-26 12:00:00 -> 2026-12-26 20:00:00 (8.0h > 4.0h)
MISSING CCP2 chill: no log records
```
