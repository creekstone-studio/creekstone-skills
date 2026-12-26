---
name: architecture-layer-rules
version: 1.0.0
display_name_en: "Architecture Layer Rules"
displayName: "架构分层依赖核对器"
description: "Architecture layer dependency checker for backend engineers and tech leads. Use when you need to check module imports against declared architecture layers and flag upward dependencies, skipped layers, dependency cycles, self imports and modules with too many outgoing imports. Reads a CSV edge list offline with the Python standard library and returns violations as text or JSON."
description_en: "Check module imports against declared architecture layers and flag upward edges, cycles and layer skips."
examples_en:
- "Check our imports against the api-service-repo layer rules"
- "Find dependency cycles in this module edge list"
- "Architecture review: which services import repositories backwards?"
triggers:
- architecture layers
- dependency rules
- layer violation
- module dependency check
- import cycles
slug: architecture-layer-rules
summary: "按声明的分层规则检查模块 import 边表：反向依赖、跨层跳跃、循环依赖、自引用与扇出过高的模块。"
tags: [architecture, dependencies, imports, layers, csv]
license: MIT
---

# Architecture Layer Rules

Takes a CSV of from,to module pairs and a layer order such as api>service>repo>util. A module may import within its own layer or downward; upward edges are high severity, cycles are listed with their full path, and modules absent from the layer list are reported as unmapped.

## When to use

- Architecture reviews where layer rules are documented but not enforced.
- Before a refactor that moves code between modules.
- Checking generated import graphs exported from static analysis tools.

## Usage

```bash
python3 scripts/layer_rules.py imports.csv
python3 scripts/layer_rules.py imports.csv --layers "api>service>repo>util"
python3 scripts/layer_rules.py imports.csv --allow-skip --json
```

## Output

`summary` holds edges, layers, unknown_modules and layer_skips; `findings` lists rule, severity, target like a -> b and message.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Layer assignment uses the first segment of each dotted module name; modules not in the layer list are reported as unmapped and skipped.

## 中文速览

按声明的分层规则检查模块 import 边表：反向依赖、跨层跳跃、循环依赖、自引用与扇出过高的模块。
