# Showcase — Nested quantifier flagged as a backtracking risk

Token-by-token explanation plus a ReDoS warning before the pattern reaches production.

```bash
python3 scripts/regex_explain.py "^(a+)+$"
```

```text
pattern: ^(a+)+$
tokens:
  ^                  start of string/line
  (a+)               group
  +                  quantifier
  $                  end of string/line
risks:
  - nested quantifier over a group can cause catastrophic backtracking
```
