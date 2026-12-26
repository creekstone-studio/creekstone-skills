---
name: graphql-schema-breaking-diff
version: 1.0.0
display_name_en: "GraphQL Schema Breaking Diff"
displayName: "GraphQL Schema 破坏性变更检查器"
description: "Review a GraphQL SDL revision for client compatibility. Use when shipping an updated graphql schema and checking whether type deletions, enum member removals, union shrinking, field return type edits or newly mandatory arguments would break existing queries. Evaluates .graphql files locally using only the Python standard library and prints a severity-ranked list or JSON with exit codes for CI."
description_en: "Review a GraphQL SDL revision for client compatibility: deletions, enum removals and mandatory arguments."
examples_en:
- "Check this GraphQL schema change for breaking changes"
- "Diff old and new schema before releasing an API update"
- "Which fields did we remove from the GraphQL schema?"
triggers:
- graphql schema diff
- breaking change graphql
- schema compatibility
- graphql api review
- field removed
slug: graphql-schema-breaking-diff
summary: "比较两份 GraphQL SDL：删除类型/字段/枚举值/联合成员、字段或参数类型变更、新增必填参数判为破坏性变更，新增项单独列出。"
tags: [graphql, schema, api, breaking-changes, diff]
license: MIT
---

# GraphQL Schema Breaking Diff

Parses each SDL into types, interfaces, inputs, enums, unions and scalars with fields and arguments. The comparison emits breaking findings G001 to G009 with severities and keeps harmless additions in a separate list so reviewers can see both sides.

## When to use

- Reviewing a schema pull request before merge.
- Planning a deprecation of old fields.
- Checking compatibility between gateway and downstream schemas.

## Usage

```bash
python3 scripts/graphql_diff.py old.graphql new.graphql
python3 scripts/graphql_diff.py old.graphql new.graphql --json
python3 scripts/graphql_diff.py schema-v1.graphql schema-v2.graphql --json
```

## Output

`breaking` lists rule, severity, target like Type.field and message; `additions` lists non-breaking additions; counts of old and new types are included.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Covers named types, inputs, enums, unions and scalars; interfaces implemented by types, directive changes and default value semantics are not fully modelled.

## 中文速览

比较两份 GraphQL SDL：删除类型/字段/枚举值/联合成员、字段或参数类型变更、新增必填参数判为破坏性变更，新增项单独列出。
