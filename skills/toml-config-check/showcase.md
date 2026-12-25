# Showcase — Duplicate key, debug flag and disabled TLS verification

Syntax validation via tomllib plus duplicate-key and risky-setting rules.

```bash
python3 scripts/toml_check.py app.toml
```

```text
files=1 parser=tomllib findings=4
  [MEDIUM] L001 <demo>/app.toml:1 debug logging enabled
  [HIGH] L002 <demo>/app.toml:2 TLS verification disabled
  [HIGH] L000 <demo>/app.toml:6 duplicate key 'server.port' (first at line 5)
  [HIGH] L007 <demo>/app.toml:0 TOML syntax error: Cannot overwrite a value (at line 6, column 10)
```
