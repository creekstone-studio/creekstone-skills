# Showcase — Weekday market-hours schedule explained

Plain-English reading plus the next three fire times from a fixed start moment.

```bash
python3 scripts/cron_explain.py "*/15 9-17 * * mon-fri" --next 3 --from 2026-01-05T08:50
```

```text
at minute 0,15,30,45 past hour 9-17 on weekday mon,tue,wed,thu,fri
next runs: 2026-01-05T09:00, 2026-01-05T09:15, 2026-01-05T09:30
```
