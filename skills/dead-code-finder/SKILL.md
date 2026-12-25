---
name: dead-code-finder
version: 1.0.0
display_name_en: "Dead Code Finder"
displayName: "Python 未引用定义查找器"
description: "Find unreferenced top-level functions, classes and variables in a Python file or package using AST analysis only. Collects definitions across all files and compares them against load references, attribute names and string-based lookups, so cross-module imports are counted as usage. Useful before refactoring or deleting legacy modules."
description_en: "AST-based detector for unreferenced top-level functions, classes and variables in Python."
examples_en:
- "Find unused top-level functions in my Python package"
- "Which classes are never referenced anywhere in this module?"
- "Check for dead code before deleting legacy files"
triggers:
- dead code
- unused functions
- find unreferenced python code
- ast unused
slug: dead-code-finder
summary: "用 AST 找出 Python 文件或包内未被任何位置引用的顶层函数、类与变量。"
tags: [python, ast, refactoring, static-analysis]
license: MIT
---

# Dead Code Finder

A static, import-free way to spot candidate dead code in Python. It parses every `.py` file under a path, records top-level functions, classes and variables, and gathers references from `ast.Name` loads, `ast.Attribute` names and string literals (catching dynamic lookups such as `getattr(obj, "helper")`). Because definitions and references are pooled across all parsed files, a helper imported by a sibling module is not falsely reported as unused. Private names starting with `_` and dunder names are skipped by default.

## When to use

- Before removing or splitting a legacy Python module.
- During a cleanup sprint when you want a ranked list of candidate deletions.
- As a read-only check that never imports or executes the target code.

## Usage

```bash
# scan a single module
python3 scripts/dead_code.py app/legacy.py

# scan a package, include private names, JSON output
python3 scripts/dead_code.py mypkg --include-private --json
```

## Output

Plain mode prints file counts and `file:line [kind] name` for each candidate. `--json` returns `files`, `definitions`, `unused_count` and the `unused` array.

## Exit codes

| code | meaning |
|---|---|
| 0 | no unused definitions found |
| 1 | at least one candidate found |
| 2 | no `.py` files or a syntax error in target |

## Limits

This is a conservative heuristic, not a whole-program call graph: decorators, entry points, plugin registries, framework method names and external callers are not modelled, and string-literal matching can cause false negatives. Always confirm a candidate with repository-wide search before deleting it.

## 中文速览

纯 AST 扫描 Python 文件/包，跨文件合并定义与引用（含 `Name` 读取、`Attribute` 与字符串动态查找），列出未被引用的顶层函数、类与变量；默认跳过 `_` 私有名和 dunder，不执行目标代码，发现候选返回 1。
