---
name: json-path-extract
version: 1.0.0
display_name_en: "JSON Path Extract"
displayName: "离线 JSONPath 提取器"
description: "Use when you need to extract values from JSON files or stdin with a practical JSONPath subset, without jq or any third-party package. Supports dot keys, bracket keys, array indexes, wildcards, recursive descent, and equality filters. Emits plain values for shell pipelines or a structured JSON report with exact match locations, match counts and no-match findings."
description_en: "Offline JSONPath extractor with filters, recursion and exact match locations."
examples_en:
- "Extract all admin user names from this JSON file"
- "Find every tag anywhere in a JSON document using recursive descent"
- "Filter an array of objects by a field value without installing jq"
triggers:
- json query
- jsonpath extract
- jq alternative
- filter json
slug: json-path-extract
summary: "用轻量 JSONPath 表达式从 JSON 中提取字段、过滤数组与递归查找。"
tags: [json, jsonpath, cli, data]
license: MIT
---

# JSON Path Extract

A read-only, offline JSONPath evaluator implemented with the Python standard library. It is a compact alternative to `jq` for the selectors that cover most everyday work: `.key`, `["key"]`, `[index]`, `[*]`, `..key`, `..*`, and `[?field=value]` equality or inequality filters on arrays of objects.

## Path syntax

| selector | meaning |
|---|---|
| `$.a.b` | nested object key |
| `$["a-b"]` | quoted key containing punctuation |
| `$.items[0]` | zero-based array index |
| `$.items[*]` | every array element or object value |
| `$..id` | recursive descent for a key at any depth |
| `$.users[?role=admin]` | objects whose `role` equals `admin` |
| `$.users[?active!=false]` | objects whose `active` is not `false` |

Filter values may be quoted strings, numbers, `true`, `false` or `null`. A path must start with `$` or a key; an unsupported selector fails with exit code 2 rather than silently returning nothing.

## When to use

- Pulling a small set of fields from API fixtures, config dumps or CI artifacts.
- Checking that a JSON document contains an expected value in an offline environment.
- Replacing a one-off `jq` dependency in a minimal container.

## Usage

```bash
python3 scripts/json_path.py data.json '$.users[?role=admin].name'
python3 scripts/json_path.py data.json '$..tags[*]' --json
cat data.json | python3 scripts/json_path.py - '$.meta.region'
```

## Exit codes

| code | meaning |
|---|---|
| 0 | at least one match |
| 1 | valid path but no match (`J001`) |
| 2 | missing file, invalid JSON or path syntax error |

## Limits

This is a practical subset, not the full RFC 9535 JSONPath specification: slice selectors, union selectors, function extensions and script expressions are not implemented. Matching is exact; there is no fuzzy key lookup.

## 中文速览

零依赖离线 JSONPath 提取器，支持点号/方括号键、数组下标、通配符、递归下降 `..key` 与 `[?k=v]` 数组过滤；`$` 可省略，默认逐行输出匹配值，`--json` 输出精确位置与命中数，退出码 1 表示无匹配、2 表示语法或文件错误。
