# Showcase — Unreferenced function and class found by AST

Static, import-free candidate detection before cleaning up a legacy module.

```bash
python3 scripts/dead_code.py legacy.py
```

```text
files=1 definitions=4 unused=3
  <demo>/legacy.py:10 [variable] RESULT
  <demo>/legacy.py:7 [class] Unused
  <demo>/legacy.py:4 [function] orphan
```
