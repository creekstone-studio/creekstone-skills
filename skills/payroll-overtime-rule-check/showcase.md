# Showcase — Workday overtime, rest-day pay and an invalid day type

Recalculates shift pay with 1.5x / 2x / 3x multipliers and flags suspicious rows.

```bash
python3 scripts/overtime_rules.py shifts.csv
```

```text
E1: regular 8.0h / OT 10.0h, total pay 2700.00
E2: regular 8.0h / OT 9.0h, total pay 1075.00
FLAG row 4 E2: SHIFT_OVER_16H 17.0h on 2026-12-21
FLAG row 5 E3: UNKNOWN_DAY_TYPE night
```
