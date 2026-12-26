# Showcase — Overlapping permits in Area A and a confined-space permit missing measures

Detects same-location overlaps and missing isolation tags per work type.

```bash
python3 scripts/permit_conflict.py permits.csv --as-of 2026-12-26
```

```text
P1 hot_work @ AreaA 2026-12-26 08:00:00 -> 2026-12-26 12:00:00
  P2 general @ AreaA 2026-12-26 10:00:00 -> 2026-12-26 14:00:00
! P3 confined_space @ AreaB 2026-12-26 09:00:00 -> 2026-12-26 11:00:00 missing attendant,ventilation
! P4 hot_work @ AreaC 2026-12-25 08:00:00 -> 2026-12-25 12:00:00
CONFLICT SIMULTANEOUS_CONFLICT @ AreaA: P1 vs P2 (2026-12-26 10:00:00 -> 2026-12-26 12:00:00)
```
