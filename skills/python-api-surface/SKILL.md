---
name: python-api-surface
version: 1.0.0
display_name_en: "Python API Surface"
displayName: "Python 公开 API 快照与破坏性变更对比器"
description: "Snapshot and diff the public Python API of a module or package using only AST from the standard library. It extracts top-level functions, classes, public methods and constants with parameter lists, default values and return annotations. Comparing two source trees or a saved JSON baseline reports removed symbols and methods, changed symbol kinds, removed parameters, newly required parameters and changed defaults, separating breaking changes from additions."
description_en: "AST-based public Python API snapshot and breaking-change diff tool."
examples_en:
- "Compare this package against the previous release for breaking API changes"
- "Snapshot public functions, classes and signatures to a JSON file"
- "Check if a parameter default or required argument changed"
triggers:
- python api diff
- breaking api check
- public api snapshot
- signature diff
slug: python-api-surface
summary: "用 AST 提取包公开符号与函数签名，对比基线检测删除、必填参数新增与默认值变更。"
tags: [python, api, ast, release]
license: MIT
---

# Python API Surface

A read-only, offline tool for tracking the public API surface of a Python package. It walks `.py` files with `ast` (no imports, no code execution) and records top-level names that do not start with `_`: functions and async functions with their parameters, defaults and return annotation, classes with their public method signatures, and assigned constants.

With `--against`, the current tree is compared either to another source path or to a saved snapshot JSON produced by `--json`. Breaking findings: `A001` removed public symbol, `A002` symbol kind changed, `A003` removed public method, `A005` removed parameter, `A006` parameter became required or a new required parameter appeared (`HIGH`), and `A007` default value changed (`MEDIUM`). Additions are reported as `A004` `INFO` and do not fail the run.

## When to use

- Before cutting a Python release, to catch accidental API removals.
- In CI when refactoring a library with downstream consumers.
- To document the exact public surface of a package as a versioned JSON snapshot.

## Usage

```bash
# save a baseline, then compare later
python3 scripts/api_surface.py mypkg/ --json > api-baseline.json
python3 scripts/api_surface.py mypkg/ --against api-baseline.json --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no breaking changes |
| 1 | at least one HIGH or MEDIUM breaking finding |
| 2 | path not found, syntax error or invalid baseline |

## Limits

Dynamic API construction (`setattr`, `__getattr__`, decorators that alter signatures) and re-exports through `__all__` in other modules are not resolved. Parameter defaults are compared as source text, so semantically equivalent expressions written differently will be reported as changed.

## 中文速览

基于 AST 的 Python 公开 API 快照与对比工具：提取顶层函数/类/公开方法/常量与参数签名；对比源码或 JSON 基线，检出符号删除、方法删除、必填参数新增与默认值变更；零执行、零依赖，退出码 1 表示破坏性变更。
