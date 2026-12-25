# Showcase — Duplicate header and mixed numeric/string column detected

Column types, null rates, cardinality and quality findings without pandas.

```bash
python3 scripts/csv_profile.py users.csv
```

```text
file=users.csv rows=3 columns=3 findings=2
  column                 type        null   unique  top
  id                     int          0%    100%  1:1, 2:1
  id                     int          0%    100%  1:1, 2:1
  amount                 float        0%    100%  10.5:1, not-a-number:1
  [HIGH] P001 duplicate header: id
  [LOW] P003 mixed types in 'amount': {'float': 2, 'string': 1}
```
