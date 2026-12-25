# Showcase — Chinese locale drops a key and a placeholder

Missing key `done` and a `{amount}` placeholder mismatch are reported in one pass.

```bash
python3 scripts/i18n_audit.py <locales-dir>
```

```text
base: en.json (3 keys)

zh.json: 2 keys, 2 issue(s)
  missing (1): done
  placeholder mismatch: checkout.pay base=['{amount}'] locale=[]

total issues: 2
```
