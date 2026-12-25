---
name: csv-key-diff-report
version: 1.0.0
display_name_en: "CSV Keyed Diff Report"
displayName: "CSV 主键差异报告器"
description: "Diff two CSV files by one or more key columns and produce a readable change report. Shows rows added, rows removed, rows with changed cells with old and new values, columns added or removed, and duplicate key warnings. Handles UTF-8 BOM, quoted fields and missing values, prints Markdown-friendly output and returns a non-zero exit code when anything differs."
description_en: "Keyed diff of two CSV files: added rows, removed rows, changed cells and column changes."
examples_en:
- "Compare the old and new price list CSV by SKU"
- "What rows changed between these two exports?"
- "Diff two CSV files with a composite key"
triggers:
- csv diff
- compare csv
- row differences
- spreadsheet diff
- sku changes
slug: csv-key-diff-report
summary: "按主键对比两份 CSV，输出新增行、删除行、逐字段变化与列增删。"
tags: [csv, data, diff, report]
license: MIT
---

# CSV Keyed Diff Report

Compares two CSV files as keyed tables instead of raw line text. You choose one or more key columns (default is the first column); the script maps rows by key and reports rows added, rows removed and rows whose cells changed, listing each changed field as old value to new value. It also reports columns added or removed and warns when a key is duplicated inside a file, keeping the first occurrence. UTF-8 BOM headers and standard quoting are handled.

## When to use

- Two exports of the same catalog or price list arrived and you need the business changes, not line edits.
- A spreadsheet was re-sorted or re-formatted, so a plain text diff is useless.
- You want a keyed comparison with a composite key such as region plus SKU.

## Usage

```bash
# diff by the first column
python3 scripts/csv_diff.py old.csv new.csv

# composite key, JSON output
python3 scripts/csv_diff.py old.csv new.csv --key region,sku --json

# limit printed rows
python3 scripts/csv_diff.py old.csv new.csv --max-rows 10
```

## Output

Plain mode prints counts per category, then lists added, removed and changed rows. `--json` returns `old_rows`, `new_rows`, `added`, `removed`, `changed`, column deltas and duplicate key diagnostics.

## Exit codes

| code | meaning |
|---|---|
| 0 | no row or column differences |
| 1 | differences found |
| 2 | bad file, missing header or unknown key column |

## Limits

The whole file is loaded into memory, so very large exports need pre-filtering. Numeric formatting is compared as text: `1.0` and `1.00` count as different unless you normalise the CSV first.

## 中文速览

按主键（可多列）对比两份 CSV，列出新增行、删除行、单元格变化、列增删和重复主键告警。适合价格表、库存表、导出表对账；发现差异退出码为 1。
