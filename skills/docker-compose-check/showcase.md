# Showcase — A duplicate host port and a hard-coded token caught

Static dependency, port and secret checks with no Docker daemon or YAML package.

```bash
python3 scripts/compose_check.py compose.yaml
```

```text
<demo>/compose.yaml: services=2 errors=2 warnings=0
  [error  ] C007 service 'web' hard-codes a secret-shaped environment value
  [error  ] C004 host port 8080 bound by multiple services: db, web
```
