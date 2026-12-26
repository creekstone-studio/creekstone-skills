---
name: sql-migration-lock-check
version: 1.0.0
display_name_en: "SQL Migration Lock Check"
displayName: "SQL 迁移锁表风险静态检查器"
description: "SQL migration lock risk checker for backend and database engineers. Use when you need to review a SQL migration file before running it in production and flag lock-heavy or destructive statements such as non-concurrent index creation, column type changes, unvalidated constraints, drops and updates without WHERE. Reads the SQL file offline with the Python standard library and reports statement-level findings as text or JSON."
description_en: "Statically flag lock-heavy and destructive statements in a SQL migration file."
examples_en:
- "Check this SQL migration for table locks"
- "Find statements that rewrite a large table"
- "Review this migration for unsafe drops before deploy"
triggers:
- sql migration review
- lock check
- alter table lock
- migration risk
- create index concurrently
slug: sql-migration-lock-check
summary: "静态检查迁移 SQL 中的锁表、重写表、整表更新和无条件删除语句。"
tags: [sql, database, migration, postgres, review]
license: MIT
---

# SQL Migration Lock Check

Splits the file into statements after blanking comments and string literals, then applies rules for patterns that commonly cause production outages: `CREATE INDEX` without `CONCURRENTLY`, `ALTER COLUMN TYPE` rewrites, `ADD CONSTRAINT` without `NOT VALID`, destructive drops and truncates, `UPDATE` or `DELETE` without `WHERE`, add-column defaults, renames and concurrent index builds inside a transaction.

## When to use

- Reviewing a migration pull request before deploy.
- Training engineers on lock-heavy DDL patterns.
- Adding a deterministic check to a migration CI job.

## Usage

```bash
python3 scripts/migration_lock.py migration.sql
python3 scripts/migration_lock.py migration.sql --dialect postgres --json
python3 scripts/migration_lock.py migration.sql --json
```

## Output

`findings` lists statement number, rule code, severity, message and an excerpt; `risk_level` and `counts` summarise the file.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Pattern-based static analysis, not a SQL parser or lock simulator. It may miss dynamic SQL and may flag safe cases; always confirm the PostgreSQL or MySQL version, table size and migration tooling behaviour before running.

## 中文速览

静态检查迁移 SQL 中的锁表、重写表、整表更新和无条件删除语句。
