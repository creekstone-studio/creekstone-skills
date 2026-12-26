# Showcase — Exactly 90 days is fine, 91 days is an overstay

Checks each traveller against 90 days in any rolling 180-day window.

```bash
python3 scripts/schengen_stay.py schengen.csv --as-of 2026-12-31
```

```text
Ann: 90 days present, max 90 in any 180-day window, 90 left
OVERSTAY Bob: 91 days present, max 91 in any 180-day window, 90 left (exceeds by 1)
```
