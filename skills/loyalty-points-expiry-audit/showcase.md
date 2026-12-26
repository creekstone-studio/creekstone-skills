# Showcase — Expired batch, soon-expiring FIFO lot and active liability

Applies FIFO redemptions and splits lots into expired, expiring soon and active.

```bash
python3 scripts/points_expiry.py points.csv --as-of 2026-12-26
```

```text
as of 2026-12-26: expired 1000, expiring <= 30d 400, outstanding 300
EXPIRED M1: 1000 pts from 2025-01-01 expire 2026-01-01
EXPIRING_SOON M2: 400 pts from 2026-01-15 expire 2027-01-15
```
