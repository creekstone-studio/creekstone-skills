---
name: csv-duplicate-check
version: 1.0.0
display_name_en: "CSV Duplicate Check"
displayName: "CSV 重复行与主键冲突检测器"
description: "Detect duplicate rows and primary-key collisions inside a single CSV file offline. Choose one or more key columns or compare entire rows, with optional case-insensitive matching. Distinguishes exact duplicate records from key collisions carrying conflicting values, reports blank key cells and duplicate headers, and outputs line-numbered groups in text or JSON."
description_en: "Offline CSV duplicate row, primary-key collision and blank-key detector."
examples_en:
- "Find duplicate rows in this CSV export"
- "Check whether the id column has collisions with different values"
- "Report blank primary key values in a user import file"
triggers:
- csv duplicate finder
- duplicate rows csv
- primary key collision
- csv dedupe check
slug: csv-duplicate-check
summary: "按指定主键或整行检测 CSV 重复记录、同键冲突与空主键值。"
tags: [csv, data, duplicate, quality]
license: MIT
---

# CSV Duplicate Check

A read-only CSV quality checker implemented with the Python standard library. It groups rows by a chosen key and reports every group of two or more rows with exact source line numbers.

## Rules

| code | severity | meaning |
|---|---|---|
| `D001` | HIGH | exact duplicate rows share the same key |
| `D002` | HIGH | key collision: same key with differing column values |
| `D003` | HIGH | blank value in one of the primary key columns |
| `D004` | MEDIUM | duplicate header column name |

## When to use

- Validating a spreadsheet export before importing it into a database with a unique constraint.
- Finding conflicting records when two data sources were merged.
- Auditing contact or inventory lists for accidental double entries.

## Usage

```bash
python3 scripts/csv_dup.py users.csv
python3 scripts/csv_dup.py users.csv --key id,email --ignore-case --json
cat users.csv | python3 scripts/csv_dup.py - --key id
```

The `--json` report includes `row_count`, `unique_keys`, `duplicate_groups` (with `exact` and `variants` flags) and all `findings`.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings |
| 1 | at least one finding |
| 2 | missing file, empty CSV, bad delimiter or unknown key column |

## Limits

This tool reports problems only; it never rewrites or deduplicates the input file. Whitespace around key values is stripped before comparison; non-key columns are compared verbatim when distinguishing `D001` from `D002`.

## 中文速览

离线 CSV 重复检测：支持 `--key` 指定单/多列主键或整行比对、`--ignore-case` 忽略大小写；区分完全重复 `D001` 与同键异值冲突 `D002`，并检出空主键与重复表头；输出行号分组与 `--json` 报告，只读不改写文件。
