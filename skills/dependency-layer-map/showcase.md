# Showcase — Architecture layer map with a reverse layer violation

Groups Python modules into layers and reports entrypoints, hubs and upward imports.

```bash
python3 scripts/layer_map.py --root pkg
```

```text
Architecture map: 3 modules across 3 layers, 0 entrypoints, 1 layer violations
  entry        1
  core         1
  shared       1
Entrypoints: (none)
  [MEDIUM] A001 utils.helpers -> main
```
