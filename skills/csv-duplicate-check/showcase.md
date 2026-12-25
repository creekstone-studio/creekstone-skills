# Showcase — Exact duplicate and conflicting key collision separated

Line-numbered duplicate groups and primary-key collision reports.

```bash
python3 scripts/csv_dup.py rows.csv --key id
```

```text
rows.csv: rows=4 unique_keys=2 duplicate_groups=2
  [D001] identical duplicate for key ['1'] on lines [2, 3]
  [D002] key collision with differing values for key ['2'] on lines [4, 5]
```
