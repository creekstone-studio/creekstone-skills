# Showcase — Filter an array of objects by role and extract a name

A lightweight JSONPath subset with no jq binary required.

```bash
python3 scripts/json_path.py users.json '$.users[?role=admin].name'
```

```text
Ada
```
