---
name: sql-antipattern-lint
version: 1.0.0
display_name_en: "SQL Antipattern Lint"
displayName: "SQL 反模式静态检查器"
description: "Lint SQL files for correctness, performance and injection anti-patterns before review or release. Detects SELECT *, UPDATE/DELETE without WHERE, comparisons to NULL instead of IS NULL, INSERT without column lists, NOT IN with nullable subqueries, leading-wildcard LIKE, string concatenation of user input and unbounded SELECT statements. Runs offline with no database connection."
description_en: "Static SQL linter for SELECT *, missing WHERE, NULL comparisons and injection risks."
examples_en:
- "Check this migration SQL for dangerous statements"
- "Find SELECT * and missing WHERE clauses in my query file"
- "Review SQL queries before running them in production"
triggers:
- sql linter
- check sql query
- sql antipattern
- unsafe sql check
slug: sql-antipattern-lint
summary: "静态检查 SQL 语句中的 SELECT *、无 WHERE 的 UPDATE/DELETE、= NULL 与字符串拼接注入风险。"
tags: [sql, database, security, linter]
license: MIT
---

# SQL Antipattern Lint

A read-only static checker for `.sql` files or stdin. It splits statements on semicolons, strips `--` and `/* */` comments, and applies eight rules: `S001` `SELECT *`, `S002` `UPDATE`/`DELETE` without `WHERE`, `S003` `INSERT` without a column list, `S004` `= NULL` / `<> NULL`, `S005` `NOT IN (SELECT ...)`, `S006` leading-wildcard `LIKE '%...'`, `S007` string concatenation of user-like identifiers and `S008` `SELECT` without `LIMIT`.

## When to use

- Before executing a hand-written migration or cleanup script against production.
- During code review of raw SQL in scripts or reports.
- When onboarding to a codebase and scanning existing queries for obvious hazards.

## Usage

```bash
# lint a SQL file
python3 scripts/sql_lint.py migration.sql

# fail on warnings as well, structured output
python3 scripts/sql_lint.py queries.sql --strict --json

# read from stdin
cat query.sql | python3 scripts/sql_lint.py -
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no error-level findings (warnings allowed unless `--strict`) |
| 1 | at least one error, or a warning under `--strict` |
| 2 | unreadable input |

## Limits

This is a regex/statement-level linter, not a SQL parser or dialect validator: it does not understand stored procedures, CTE scoping, quoted identifiers containing semicolons or database-specific syntax. It never connects to a database and cannot verify schema validity or query plans.

## 中文速览

离线静态扫描 SQL：`SELECT *`、无 `WHERE` 的 `UPDATE/DELETE`、`= NULL`、缺列名的 `INSERT`、`NOT IN (SELECT)`、前置 `%` 的 `LIKE`、用户输入拼接与无 `LIMIT` 的 `SELECT`；按语句编号输出规则码与严重级别，error 级命中时退出码 1。
