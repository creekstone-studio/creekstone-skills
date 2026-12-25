# Showcase — Three classic SQL hazards in a migration script

SELECT *, an unscoped DELETE and a NULL comparison are caught before execution.

```bash
python3 scripts/sql_lint.py migration.sql
```

```text
statements=3 errors=3 warnings=0
  #1 [error  ] S001 SELECT * breaks when columns are added; list columns explicitly
  #1 [info   ] S008 SELECT without LIMIT may return unbounded rows
  #2 [error  ] S002 UPDATE/DELETE without WHERE affects every row
  #3 [error  ] S004 Comparing with NULL yields UNKNOWN; use IS NULL / IS NOT NULL
```
