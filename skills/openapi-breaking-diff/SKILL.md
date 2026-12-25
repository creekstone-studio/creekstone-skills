---
name: openapi-breaking-diff
version: 1.0.0
display_name_en: "OpenAPI Breaking Change Diff"
displayName: "OpenAPI 破坏性变更对比器"
description: "Compare two OpenAPI 2.0 or 3.x JSON specifications and classify every difference as breaking, info-level or removed. Flags removed paths and operations, removed parameters, new required parameters, parameters that became required, type changes, newly required request fields, removed request or response fields, and removed response codes. Resolves local $ref pointers and reports breaking count for CI gating."
description_en: "Diff two OpenAPI JSON specs and flag breaking changes such as removed fields and new required parameters."
examples_en:
- "Is this OpenAPI change breaking for clients?"
- "Compare the old and new swagger.json before release"
- "What broke between API v1 and v2?"
triggers:
- openapi diff
- breaking api change
- swagger compare
- api compatibility
- schema diff
slug: openapi-breaking-diff
summary: "比较两份 OpenAPI JSON 规范，逐条标出破坏性变更、普通变更和信息项。"
tags: [api, openapi, compatibility, diff]
license: MIT
---

# OpenAPI Breaking Change Diff

Compares two OpenAPI JSON documents and classifies each change. Breaking changes include: a path or operation removed, a parameter removed, a new required parameter, an optional parameter that became required, a parameter or request-field type change, a request body that became required, a request field that became required or was removed, a response code or response field removed, and a response field that became required or changed type. Additions that are safe for existing clients are reported as info. Local `$ref` pointers into `#/components` or `#/definitions` are resolved before comparison.

## When to use

- You are about to merge an API change and want to know whether existing clients break.
- You generate a spec in CI and need a gate that fails on breaking edits.
- You maintain several service versions and need a quick consumer-impact summary.

## Usage

```bash
# human-readable report
python3 scripts/openapi_diff.py old.json new.json

# JSON report for tooling or PR comments
python3 scripts/openapi_diff.py old.json new.json --json

# report everything but never fail the exit code
python3 scripts/openapi_diff.py old.json new.json --fail-on never
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no breaking changes (or `--fail-on never`) |
| 1 | at least one breaking change |
| 2 | unreadable file, invalid JSON or non-object spec |

## Limits

Input must be JSON; YAML specs need converting first with a YAML-to-JSON step. The comparison covers paths, operations, parameters, JSON request and response schemas and response codes; it does not cover webhooks, callbacks, security schemes, enums or examples.

## 中文速览

对比新旧两份 OpenAPI JSON 规范，列出破坏性变更：接口或参数被删、新增必填参数、字段必填化、类型变化、响应码或响应字段被删等。`$ref` 会先展开，退出码 1 可直接做 CI 卡口。
