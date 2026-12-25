---
name: csv-json-convert
version: 1.0.0
display_name_en: "CSV JSON Convert"
displayName: "CSV 转 JSON 与类型推断工具"
description: "Use when converting CSV files or stdin into JSON arrays or NDJSON with optional type inference and column quality reporting. Strips UTF-8 BOM, detects duplicate or blank headers, flags ragged rows, and reports inferred column types. Supports custom delimiters, string-only mode and a structured JSON report, using only the Python standard library."
description_en: "Offline CSV to JSON and NDJSON converter with type inference and format findings."
examples_en:
- "Convert this CSV file into a JSON array with inferred types"
- "Turn a pipe-delimited CSV into NDJSON without type inference"
- "Check a CSV for duplicate headers and ragged rows while converting"
triggers:
- csv to json
- csv converter
- ndjson convert
- csv type inference
slug: csv-json-convert
summary: "把 CSV 转成 JSON 或 NDJSON，自动推断数值/布尔/空值并报告格式问题。"
tags: [csv, json, conversion, data]
license: MIT
---

# CSV JSON Convert

A read-only CSV to JSON converter built on `csv` and `json` from the Python standard library. It infers `int`, `float`, `bool` and `null` from cell text, or keeps every value as a string with `--no-infer`. A UTF-8 BOM is stripped automatically and reported as `C001`.

## Findings

| code | meaning |
|---|---|
| `C001` | UTF-8 BOM stripped from the header |
| `C002` | duplicate header column name |
| `C003` | blank header column |
| `C004` | blank line skipped |
| `C005` | row has a different number of fields than the header (HIGH) |

Rows with missing trailing fields are padded with empty strings and overlong fields are truncated to the header width so conversion always produces well-formed objects; the mismatch is still reported on stderr and in `--json`.

## When to use

- Preparing fixture data for APIs, tests or static sites.
- Auditing exported spreadsheets before importing them into a database.
- Converting logs or reports in CI without installing `pandas` or `csvkit`.

## Usage

```bash
python3 scripts/csv_to_json.py users.csv
python3 scripts/csv_to_json.py users.csv --ndjson --no-infer
python3 scripts/csv_to_json.py users.csv --delimiter ';' --json
```

The default mode prints a JSON array to stdout; `--json` prints a structured report containing `columns`, `row_count`, `column_types`, `rows` and `findings`.

## Exit codes

| code | meaning |
|---|---|
| 0 | converted with no findings |
| 1 | converted with at least one finding |
| 2 | missing file, empty CSV or invalid delimiter |

## Limits

Type inference is per cell, not per column: a single non-numeric value leaves that row's cell as a string while other rows in the same column become numbers. Embedded newlines inside quoted CSV cells are supported by `csv.reader`.

## 中文速览

离线 CSV→JSON/NDJSON 转换器：自动推断整数、浮点、布尔和空值，支持 `--no-infer`、`--delimiter`、`--ndjson` 与 `--json` 报告；检出 BOM、重复/空表头与列数不齐的行，零第三方依赖，退出码可接 CI。
