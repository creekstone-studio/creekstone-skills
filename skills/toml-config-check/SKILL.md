---
name: toml-config-check
version: 1.0.0
display_name_en: "TOML Config Check"
displayName: "TOML 语法、重复键与危险配置检查器"
description: "Validate TOML configuration files offline using tomllib on Python 3.11+ with a line-based fallback on older interpreters. Detects TOML syntax errors and duplicate keys (including repeated tables and keys across sections), plus risky settings such as debug mode, disabled TLS verification, binding to 0.0.0.0, hard-coded credentials, wildcard CORS origins and insecure flags. Read-only with JSON output for CI."
description_en: "Offline TOML syntax, duplicate-key and risky configuration checker for CI."
examples_en:
- "Validate pyproject.toml and look for duplicate keys"
- "Check this TOML config for disabled TLS verification or hard-coded secrets"
- "Audit all .toml files in a project before release"
triggers:
- toml check
- toml validate
- config security audit
- duplicate toml key
slug: toml-config-check
summary: "解析 TOML 并检出重复键、语法错误以及 debug、关闭 TLS 校验、明文密钥等风险配置。"
tags: [toml, config, security, validation]
license: MIT
---

# TOML Config Check

A read-only, offline checker for TOML configuration files. On Python 3.11+ it validates syntax with the built-in `tomllib`; on older versions it degrades gracefully to line-based checks only.

Duplicate keys are tracked using a `table.key` path across section headers, so repeated keys inside the same table or repeated table definitions are reported with both the offending line and the first occurrence (`L000`). Syntax errors are reported as `L007`. Risky-setting rules: `L001` debug enabled, `L002` TLS verification disabled, `L003` binding to `0.0.0.0`, `L004` hard-coded credential-shaped value, `L005` wildcard CORS origin and `L006` insecure flag enabled.

## When to use

- Validating `pyproject.toml`, application configs and CI tool settings.
- Checking for accidentally committed debug flags or plain-text credentials.
- Catching duplicate keys that some parsers silently overwrite.

## Usage

```bash
python3 scripts/toml_check.py pyproject.toml
python3 scripts/toml_check.py config/ --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings |
| 1 | at least one finding |
| 2 | path not found or read error |

## Limits

Risky-setting patterns are line-oriented heuristics, so multiline arrays or values assembled from environment variables are not evaluated semantically. On Python versions below 3.11, full TOML syntax validation is unavailable and the report field `parser` shows `line-only`.

## 中文速览

离线检查 TOML 配置：Python 3.11+ 用内置 `tomllib` 校验语法，跨表追踪重复键；检出 debug=true、关闭 TLS 校验、监听 0.0.0.0、硬编码凭据、通配符 CORS 与 insecure 标志；支持目录与 `--json`。
