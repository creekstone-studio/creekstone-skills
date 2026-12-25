---
name: json-schema-validate
version: 1.0.0
display_name_en: "JSON Schema Validate"
displayName: "轻量 JSON Schema 校验器"
description: "Validate a JSON document against a JSON Schema file offline before shipping config or API fixtures. Implements a practical draft-07 subset: type, required, properties, additionalProperties, enum, const, pattern, string and numeric bounds, item constraints, uniqueItems, allOf/anyOf/oneOf/not and local $ref. Prints every violation with its JSON path."
description_en: "Offline JSON Schema draft-07 subset validator that reports every violation by JSON path."
examples_en:
- "Validate this config.json against its schema"
- "Check whether my API fixture matches the JSON Schema"
- "Why does my JSON document fail schema validation?"
triggers:
- json schema validate
- validate json file
- check json against schema
- schema errors
slug: json-schema-validate
summary: "用 JSON Schema（draft-07 子集）离线校验 JSON 文件，逐条报出字段路径与失败原因。"
tags: [json, schema, validation, config]
license: MIT
---

# JSON Schema Validate

A self-contained JSON Schema validator that uses only the Python standard library, so you can check config files, API fixtures and test payloads in CI without installing `jsonschema`. It walks the document recursively and reports each failing keyword with a JSON path such as `$.items[2].price`. Supported keywords: `type` (single or list), `required`, `properties`, `additionalProperties` (boolean or schema), `enum`, `const`, `pattern`, `minLength`, `maxLength`, `minimum`, `maximum`, `exclusiveMinimum`, `exclusiveMaximum`, `minItems`, `maxItems`, `items`, `uniqueItems`, `minProperties`, `maxProperties`, `allOf`, `anyOf`, `oneOf`, `not` and local `$ref` pointers (`#/definitions/...`).

## When to use

- Before committing a hand-edited JSON config file.
- In a lightweight CI job where adding a Python dependency is not worth it.
- When you need a readable list of every violation instead of stopping at the first error.

## Usage

```bash
# validate a document against a schema
python3 scripts/schema_validate.py config.json schema.json

# structured output for tooling
python3 scripts/schema_validate.py config.json schema.json --json
```

## Output

Plain mode prints `VALID` or `INVALID (N errors)` followed by one line per violation. `--json` returns `valid`, `error_count` and the `errors` array.

## Exit codes

| code | meaning |
|---|---|
| 0 | document validates against the schema |
| 1 | one or more validation errors |
| 2 | unreadable file or malformed JSON |

## Limits

This is a draft-07 subset: remote `$ref`, `format` assertion, `dependentRequired`, `if`/`then`/`else`, `contains` and `propertyNames` are not implemented. For full spec compliance use a dedicated validator library.

## 中文速览

仅用 Python 标准库实现的 JSON Schema（draft-07 子集）校验器：支持 type/required/properties/additionalProperties/enum/const/pattern/数值与长度边界/items/allOf/anyOf/oneOf/not 与本地 `$ref`，逐条输出 `$.a.b[0]` 级错误路径，退出码 1 表示校验失败。
