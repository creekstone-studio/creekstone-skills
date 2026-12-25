# Showcase — Three-module circular import detected statically

Uses ast and Tarjan SCC; no module is imported, so side-effectful packages are safe to scan.

```bash
python3 scripts/cycle_finder.py path/to/mypkg
```

```text
modules=4 edges=3 cycles=1
  CYCLE: mypkg.a -> mypkg.b -> mypkg.c -> mypkg.a
```
