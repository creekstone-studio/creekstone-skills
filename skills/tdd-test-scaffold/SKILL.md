---
name: tdd-test-scaffold
version: 1.0.0
display_name_en: "TDD Test Case Scaffold"
displayName: "TDD 测试用例骨架生成器"
description: "TDD and unit test scaffold generator for Python functions. Use when starting test-driven development, adding missing unit tests, or turning a module's public signatures into a structured test plan without executing the code under test. Reads AST only, derives boundary cases from type annotations, parameter names and exception handling, and prints a pytest skeleton with skipped placeholders or a structured JSON plan. Offline, read-only and standard library only."
description_en: "Offline pytest skeleton and boundary-case planner from Python AST."
examples_en:
- "Generate a pytest skeleton for this Python module before writing tests"
- "Derive boundary cases for public functions using TDD"
- "Plan unit tests for edge cases without executing the code"
triggers:
- tdd
- unit test
- pytest scaffold
- test plan
- boundary cases
slug: tdd-test-scaffold
summary: "从 Python AST 提取公开函数与边界条件，生成 pytest 骨架。"
tags: [tdd, testing, pytest, python]
license: MIT
---

# TDD Test Case Scaffold

A deterministic starting point for test-driven development. It reads a Python file's AST without importing or executing it, then proposes concrete test functions for each public function or method based on signatures, type hints and control flow.

## Case derivation

- Always includes a `nominal` case.
- `str` annotations or text-like parameter names add an empty-string case.
- `list`/sequence annotations or collection names add an empty-collection case.
- Numeric annotations add zero and negative cases.
- Payload-like names add a `None` case.
- `try`/`raise` in the body adds an invalid-input exception case.

Each generated test calls `pytest.skip('fill in assertion')` so the skeleton is safe to paste into a test suite and will not produce false passes before you write real assertions. `--json` returns the full callable inventory, complexity scores, suggested cases and skeleton text.

## When to use

- At the start of a TDD red-green-refactor cycle.
- When a legacy module has no tests and you need an inventory of public behavior.
- As a checklist for code review to spot untested branches.

## Usage

```bash
python3 scripts/tdd_scaffold.py src/calc.py
python3 scripts/tdd_scaffold.py src/calc.py --module src.calc --json
cat src/calc.py | python3 scripts/tdd_scaffold.py --stdin
```

## Exit codes

| code | meaning |
|---|---|
| 0 | skeleton generated and no callable exceeds `--max-complexity` |
| 1 | skeleton generated, but at least one callable has high cyclomatic complexity |
| 2 | missing file or Python syntax error |

## Limits

The tool does not infer expected values or run your code: every assertion is a placeholder for you to complete. Private names starting with `_` are skipped, and complexity is a simple AST heuristic rather than a full metrics suite.

## 中文速览

离线 TDD / 单元测试骨架生成器：只读 Python AST，提取公开函数与方法、参数类型与分支复杂度，推导空串/空集合/零与负数/None/异常路径等边界用例，输出可粘贴的 pytest 骨架或 `--json` 测试计划；绝不执行被测代码。
