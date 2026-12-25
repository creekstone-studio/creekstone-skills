# Showcase — Pre-commit coverage score and missing guards

Scores lint, format, secret, test and typecheck coverage across shared hooks and scripts.

```bash
python3 scripts/precommit_audit.py --root .
```

```text
Pre-commit coverage: 60.0% | covered=lint,secret,test | missing=format,typecheck
  [MEDIUM] P003: No format guard detected in hooks or project scripts
  [MEDIUM] P003: No typecheck guard detected in hooks or project scripts
```
