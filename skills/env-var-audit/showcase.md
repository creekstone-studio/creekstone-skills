# Showcase — Code reads API_URL but the template never documents it

`API_URL` is used in code and missing from `.env.example`; `OLD_KEY` is documented but never referenced.

```bash
python3 scripts/env_audit.py --root <project>
```

```text
root: <your-project>
template: <your-project>/.env.example  (2 keys)
code references: 2 keys

USED IN CODE, MISSING FROM TEMPLATE (1):
  - API_URL  e.g. app.py:3

IN TEMPLATE, NOT REFERENCED IN CODE (1):
  - OLD_KEY

TEMPLATE KEYS WITH EMPTY VALUES (1): OLD_KEY
```
