# Showcase — Risky settings and a duplicate key caught without PyYAML

Indentation-based YAML audit using only the Python standard library.

```bash
python3 scripts/yaml_check.py app.yaml
```

```text
line 1: [Y004] debug-style flag 'debug' enabled
line 2: [Y004] certificate verification disabled via 'verify_ssl'
line 4: [Y004] 'host' binds all interfaces (0.0.0.0)
line 5: [Y002] duplicate key 'host'
```
