# Showcase — Shift a UTC timestamp by two days and convert to +08:00

ISO-8601 differences, shifts and fixed-offset conversion with calendar metadata.

```bash
python3 scripts/date_calc.py 2026-12-25T10:00:00Z --add 2d --tz +08:00
```

```text
2026-12-27T18:00:00+08:00
weekday=Sunday iso_week=52 day_of_year=361
```
