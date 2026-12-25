---
name: csv-schema-profile
version: 1.0.0
display_name_en: "CSV Schema Profile"
displayName: "CSV 列画像与类型检查器"
description: "Profile a CSV file offline without pandas or any third-party package. For every column it infers a type from int, float, bool, date or string, computes null rate, unique count and unique rate, and lists the most frequent values. It also flags duplicate headers, rows whose width differs from the header, mixed types within a column and mostly empty columns. Complements row-by-row CSV diff tools."
description_en: "Offline CSV column profiler for types, nulls, cardinality and data quality issues."
examples_en:
- "Profile this CSV to see column types, null rates and top values"
- "Find mixed types or duplicate headers in an exported CSV"
- "Check data quality of a dataset before importing it"
triggers:
- csv profile
- csv data quality
- column type inference
- csv schema check
slug: csv-schema-profile
summary: "离线推断 CSV 列类型、空值率、唯一率与高频值，发现混合类型与重复表头。"
tags: [csv, data-quality, analysis, profile]
license: MIT
---

# CSV Schema Profile

A read-only, offline CSV profiler implemented with `csv` and `collections` from the standard library. It is designed for exploratory data quality checks before loading a file into a database or spreadsheet.

For each column the tool reports inferred type (`int`, `float`, `bool`, `date`, `string`, or `empty`), non-empty count, null rate, unique count, unique rate and the top N most frequent values (`--top`, default 3). Findings: `P001` duplicate header names, `P002` rows with a different number of fields than the header, `P003` mixed types affecting at least 2% of non-empty values, and `P004` columns that are at least 50% empty.

## When to use

- Inspecting an unfamiliar CSV export before writing import code.
- Checking for mixed numeric/string columns or unexpectedly sparse fields.
- Auditing header hygiene and row width consistency in ETL inputs.

## Usage

```bash
python3 scripts/csv_profile.py users.csv
python3 scripts/csv_profile.py users.csv --top 5 --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings |
| 1 | at least one quality finding |
| 2 | file not found or empty CSV |

## Limits

Type inference samples every non-empty cell but uses simple pattern matching, so locale-formatted numbers and non-ISO dates are classified as strings. All rows are held in memory, which is fine for typical repository-sized CSVs but not for multi-gigabyte files.

## 中文速览

零依赖离线 CSV 列画像：逐列推断 int/float/bool/date/string，给出空值率、唯一率与高频值；检出重复表头、行宽不齐、混合类型和半数以上空列；支持 `--top` 与 `--json`。
