---
name: config-json-diff
version: 1.0.0
display_name_en: "Config JSON Diff"
displayName: "JSON 配置逐键差异器"
description: "Compare two JSON configuration files key by key before deploying or reviewing a change. Flattens nested objects and arrays into JSON paths such as $.db.pool[0].max, then reports added, removed and changed values including type changes, with optional path prefixes to ignore. Read-only and offline with only the Python standard library."
description_en: "Flatten and diff two JSON configs by key path, reporting added, removed and changed values."
examples_en:
- "What changed between these two config.json files?"
- "Diff JSON configs and ignore the metadata section"
- "Show added, removed and changed keys in my JSON fixtures"
triggers:
- json diff
- compare json files
- config diff
- json key changes
slug: config-json-diff
summary: "把两份 JSON 扁平化为键路径后对比，列出新增、删除、值变更与类型变更，支持忽略前缀。"
tags: [json, diff, config, review]
license: MIT
---

# Config JSON Diff

A path-level diff for JSON documents. Unlike a line-based `diff`, it ignores formatting and key ordering: both documents are flattened into `$.a.b[0].c` paths, then compared as key/value maps. A change is reported whenever the value differs or the JSON type changes (for example `"1"` becoming `1`), so silent type drift in configuration cannot slip through. `--ignore` accepts path prefixes such as `$.meta` or `$.build.timestamp`.

## When to use

- Reviewing a production config change without being distracted by indentation diffs.
- Comparing generated JSON fixtures before and after a code change.
- Checking that a migration preserved every existing key while adding new ones.

## Usage

```bash
# compare two configs
python3 scripts/json_diff.py old.json new.json

# ignore volatile sections and emit JSON
python3 scripts/json_diff.py old.json new.json --ignore '$.meta' '$.generated_at' --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | documents are identical after flattening and ignores |
| 1 | at least one added, removed or changed path |
| 2 | missing or malformed JSON file |

## Limits

Array comparison is positional: inserting an item at index 0 appears as a change at every subsequent index rather than as a single insertion. Large binary or base64 values are compared as strings; there is no semantic merge or three-way diff.

## 中文速览

把两份 JSON 扁平化为 `$.a.b[0].c` 键路径后逐键对比，忽略格式与键顺序，列出新增/删除/值变更与类型变更（如 `"1"` → `1`），支持 `--ignore` 忽略易变前缀；有差异返回 1，适合配置评审与 CI 校验。
