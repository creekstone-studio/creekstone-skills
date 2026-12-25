---
name: yaml-config-check
version: 1.0.0
display_name_en: "YAML Config Check"
displayName: "YAML 缩进与危险配置静态检查器"
description: "Audit YAML configuration files offline without PyYAML or any third-party package. A compact indentation parser builds a mapping and sequence tree, then checks for tab indentation, duplicate keys, unclosed quotes, unparseable lines, empty documents and risky settings such as debug flags, disabled TLS verification, wildcard binds and floating image tags."
description_en: "Stdlib-only YAML indentation, duplicate-key and risky-setting checker."
examples_en:
- "Check this YAML config for duplicate keys and indentation errors"
- "Find disabled TLS verification or debug flags in our YAML files"
- "Validate a YAML file offline without installing PyYAML"
triggers:
- yaml lint
- yaml check
- duplicate yaml key
- yaml config audit
slug: yaml-config-check
summary: "纯标准库检查 YAML 缩进、重复键、引号闭合与危险配置值。"
tags: [yaml, config, lint, security]
license: MIT
---

# YAML Config Check

A read-only, offline YAML checker written from scratch with the Python standard library. It parses indentation-based mappings, inline sequences and scalar types (`true`/`false`, `null`, integers, floats, quoted strings), strips comments outside quotes, and reports concrete line numbers.

## Rules

| code | severity | meaning |
|---|---|---|
| `Y001` | HIGH | tab indentation or sequence/mapping at unexpected indentation |
| `Y002` | HIGH | duplicate key in the same mapping |
| `Y003` | HIGH | unclosed single or double quote |
| `Y004` | HIGH/MEDIUM | risky setting: `debug: true`, `verify_ssl: false`, `host: 0.0.0.0` |
| `Y005` | MEDIUM | floating container image tag ending in `:latest` |
| `Y006` | MEDIUM | empty document |
| `Y007` | HIGH | line that cannot be parsed as a mapping entry |

Use `--json` to obtain both the parsed tree and the sorted findings list.

## When to use

- CI validation of YAML config in environments where PyYAML is unavailable.
- Quick review of deployment manifests and service settings before merge.
- Catching silent duplicate keys that many parsers resolve by last-value-wins.

## Usage

```bash
python3 scripts/yaml_check.py config.yaml
python3 scripts/yaml_check.py config.yaml --json
cat config.yaml | python3 scripts/yaml_check.py -
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings |
| 1 | findings detected |
| 2 | unclosed quote (parse failure) or unreadable file |

## Limits

This is a compact indentation parser, not a full YAML 1.2 implementation: flow collections (`{a: 1}`, `[1, 2]`), anchors, aliases, merge keys and multi-line block scalars (`|`, `>`) are not interpreted. For those constructs, validate with a full YAML parser as well.

## 中文速览

纯标准库离线 YAML 检查器：缩进树解析，检出 tab 缩进、重复键、未闭合引号、无法解析的行、空文档，以及 `debug: true`、`verify_ssl: false`、`0.0.0.0` 与 `:latest` 等危险配置；支持 `--json` 与 stdin，退出码 1/2 可接 CI。
