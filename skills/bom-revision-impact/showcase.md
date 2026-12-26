# Showcase — Added component and quantity change with where-used impact

Diffs two BOM revisions and walks the where-used graph upward.

```bash
python3 scripts/bom_impact.py old_bom.csv new_bom.csv
```

```text
P1: +['C3'] -[] qty [('C2', 2.0, 3.0)]
where-used affected: P1, P2
```
