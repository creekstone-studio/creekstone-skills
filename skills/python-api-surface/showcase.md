# Showcase — Removed function and newly required parameter

AST-only public API snapshot and breaking-change diff, with no code execution.

```bash
python3 scripts/api_surface.py v2/ --against v1/
```

```text
old=2 new=1 findings=2
  [HIGH] A006 parameter 'host' in 'connect' became required
  [HIGH] A001 removed public symbol 'legacy' (function)
```
