---
name: sqlite-schema-diff
version: 1.0.0
display_name_en: "SQLite Schema Diff"
displayName: "SQLite 表结构差异对比器"
description: "Compare the schema of two SQLite database files and report every difference. Lists tables added or removed, columns added, removed or changed in type, NOT NULL, default and primary key, and indexes added or removed. With --sql it also sketches a migration: ALTER TABLE ADD COLUMN statements, CREATE INDEX statements, and manual notes for operations SQLite cannot do in place such as dropping or retyping a column."
description_en: "Diff two SQLite database schemas and sketch ALTER TABLE migration SQL for the changes."
examples_en:
- "What changed between these two SQLite databases?"
- "Generate migration SQL from the old schema to the new one"
- "Compare sqlite schemas before shipping the migration"
triggers:
- sqlite diff
- schema compare
- database migration
- table structure diff
- sqlite alter
slug: sqlite-schema-diff
summary: "对比两个 SQLite 库的表结构，列出新增/删除/变更的列和索引，并生成迁移 SQL 草案。"
tags: [sqlite, database, schema, migration]
license: MIT
---

# SQLite Schema Diff

Opens two SQLite database files read-only and compares their table definitions through `sqlite_master` and `PRAGMA table_info`. For every table it reports columns added, removed or changed in type, `NOT NULL`, default value or primary key status, plus indexes added or removed. With `--sql` the script drafts a migration sketch: `CREATE TABLE` statements for new tables, `ALTER TABLE ADD COLUMN` for added columns with their defaults, `CREATE INDEX` for new indexes, and explicit manual notes for drops or type changes that SQLite cannot perform in place.

## When to use

- You have an old and a new database file and need the schema delta without diffing dumps.
- You are writing a migration and want a starting sketch plus a list of steps that need a table rebuild.
- You want a CI check that fails when the committed schema drifts from what the code creates.

## Usage

```bash
# schema diff summary
python3 scripts/schema_diff.py old.db new.db

# JSON plus migration SQL sketch
python3 scripts/schema_diff.py old.db new.db --json --sql

# print only the sketch when differences exist
python3 scripts/schema_diff.py old.db new.db --sql
```

## Output

Plain mode prints table counts, added or removed tables, per-table column changes and index changes. `--json` returns `tables_added`, `tables_removed`, `tables_changed`, `indexes_added`, `indexes_removed` and `migration_sql`.

## Exit codes

| code | meaning |
|---|---|
| 0 | schemas match |
| 1 | at least one schema difference |
| 2 | unreadable file or SQLite error |

## Limits

Model-level comparison only: row data, triggers, views, virtual tables, collations and foreign keys are not compared in this version, and the migration sketch is a starting point that you should review before running on production data.

## 中文速览

只读打开两个 SQLite 库，对比表、列（类型/非空/默认值/主键）与索引差异；`--sql` 会生成迁移草案（新增表、加列、建索引）并对删列、改类型等 SQLite 不能原地完成的变更给出人工提示。
