# Showcase — Detect renamed near-duplicate functions with AST fingerprints

Combines structural and literal similarity to catch copy-paste logic despite renamed variables.

```bash
python3 scripts/near_dup.py --root src
```

```text
Near-duplicate scan: 2 functions, 1 pair(s) >= 0.82
  [0.898] near_duplicate: a.py:1 calc_total  <->  b.py:1 compute_sum
```
