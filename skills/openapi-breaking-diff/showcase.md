# Showcase — Response field removed and another became required

Both response changes are flagged breaking and the exit code is 1.

```bash
python3 scripts/openapi_diff.py old.json new.json
```

```text
breaking: 2  total changes: 2
  [BREAKING] response_field_removed GET /users - [200] response field removed: name
  [BREAKING] response_required_field_narrowed GET /users - [200] response field now required: id
```
