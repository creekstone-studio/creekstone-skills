# Showcase — A new key and a silent integer-to-string type drift

Path-level diff that ignores formatting and highlights type changes.

```bash
python3 scripts/json_diff.py old.json new.json
```

```text
total=2 added=1 removed=0 changed=1
  ADDED    $.cache
  CHANGED  $.db.pool: 5 -> '5'
```
