# Showcase — Legacy dispatch file ranked above a small helper

Ranks files by size, longest function, branches and TODOs.

```bash
python3 scripts/refactor_candidates.py src --top 2
```

```text
scanned 2 file(s); top 2 by refactor score (threshold 120)
score  lines  longest  maxP  branch  todo  path
  218     45       45     1      15     1  <demo>/src/legacy.py
   16      2        2     2       0     0  <demo>/src/small.py
```
