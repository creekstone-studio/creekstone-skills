# Showcase — Three JSON Schema violations reported by path

Each error names the JSON path and keyword that failed, with no third-party packages.

```bash
python3 scripts/schema_validate.py config.json schema.json
```

```text
INVALID (3 errors)  <demo>/config.json
  - $.name: shorter than minLength 2
  - $.age: below minimum 0
  - $.extra: additional property not allowed
```
