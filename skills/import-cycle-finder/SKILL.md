---
name: import-cycle-finder
version: 1.0.0
display_name_en: "Import Cycle Finder"
displayName: "Python 模块循环依赖检测"
description: "Find circular imports in a Python package without executing any code. Parses every .py file with ast, resolves absolute and relative imports back to modules in the package, builds a dependency graph and uses Tarjan's strongly connected components algorithm to list each cycle. Useful before refactoring or extracting a shared module."
description_en: "Detect circular imports in a Python package using AST and Tarjan SCC, without importing code."
examples_en:
- "Are there circular imports in my Python package?"
- "Find import cycles before I refactor this module"
- "Show dependency cycles across the package"
triggers:
- circular import
- import cycle finder
- python dependency cycle
- module cycle check
slug: import-cycle-finder
summary: "用 AST 建模块导入图并以 Tarjan 强连通分量找出 Python 包内的循环依赖。"
tags: [python, architecture, refactoring, ast]
license: MIT
---

# Import Cycle Finder

A static cycle detector for Python packages. It walks a package directory, maps each `.py` file to its dotted module name, extracts `import` and `from ... import` statements with `ast`, resolves relative imports (`level > 0`) and nearest-package prefixes, and runs Tarjan's strongly connected components algorithm to identify cycles. Because it never imports the modules, it works even when dependencies are missing or initialization has side effects.

## When to use

- When a package hits `ImportError: cannot import name ...` caused by a circular import.
- Before splitting a large module into smaller ones.
- As a lightweight architectural check in CI for packages that should stay acyclic.

## Usage

```bash
# scan a package directory
python3 scripts/cycle_finder.py path/to/mypkg

# structured output
python3 scripts/cycle_finder.py path/to/mypkg --json
```

## Output

Plain mode prints module and edge counts followed by one `CYCLE: a -> b -> a` line per cycle. `--json` returns `modules`, `edges`, `cycles` and `cycle_count`.

## Exit codes

| code | meaning |
|---|---|
| 0 | no circular imports found |
| 1 | one or more cycles found |
| 2 | directory has no `.py` files |

## Limits

Only intra-package edges are considered; third-party imports and dynamic `__import__`/`importlib` calls are ignored. A strongly connected component with more than two modules is reported as one cycle group rather than enumerating every elementary cycle inside it. Syntax errors in a file are skipped silently rather than failing the scan.

## 中文速览

用 `ast` 解析 Python 包内所有 `.py`，解析绝对与相对导入构造模块依赖图，再用 Tarjan 强连通分量算法列出循环依赖；不执行代码、不依赖第三方包，发现环时退出码 1，适合重构前与 CI 架构检查。
