---
name: coverage-gap-report
version: 1.0.0
display_name_en: "Coverage Gap Report"
displayName: "测试覆盖率缺口排序器"
description: "Rank test coverage gaps from a Cobertura coverage.xml file before merging a change. Computes per-file coverage percentage, compacts missed lines into ranges and sorts files by a risk score combining missed-line count and uncovered share, then flags every file below a configurable threshold. Read-only and offline."
description_en: "Parse Cobertura XML to rank low-coverage files and compact uncovered line ranges."
examples_en:
- "Which files have the worst test coverage gaps?"
- "List files below 80% coverage with uncovered line ranges"
- "Summarize uncovered lines from coverage.xml"
triggers:
- coverage report
- uncovered lines
- cobertura xml
- low coverage files
slug: coverage-gap-report
summary: "解析 Cobertura coverage.xml，按风险排序低覆盖率文件并列出未覆盖行区间。"
tags: [testing, coverage, quality, cobertura]
license: MIT
---

# Coverage Gap Report

A focused reader for Cobertura `coverage.xml` reports produced by pytest-cov, coverage.py, JaCoCo and similar tools. For every `<class filename=...>` it merges `<line number hits>` entries, computes the covered percentage, compacts missed line numbers into ranges such as `12-18, 44`, and calculates a risk score of `missed_lines * (1 - coverage_pct/100)`. Files are sorted by descending risk so the most valuable test-writing targets appear first.

## When to use

- After running a test suite and deciding where to add tests next.
- In CI as a soft quality gate with `--min-coverage` on a per-file basis.
- When a single large drop in coverage needs a readable breakdown by file.

## Usage

```bash
# rank every file with default 80% threshold
python3 scripts/coverage_gap.py coverage.xml

# stricter threshold, top 10, JSON output
python3 scripts/coverage_gap.py coverage.xml --min-coverage 90 --top 10 --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | every file meets `--min-coverage` |
| 1 | at least one file below the threshold |
| 2 | missing or malformed XML |

## Limits

Only Cobertura-style XML is supported; LCOV `.info` files and JaCoCo XML in its native schema are not parsed. Branch coverage and line complexity are ignored, so a single uncovered line on a long line of code counts the same as a simple assignment.

## 中文速览

解析 Cobertura `coverage.xml`，按文件计算行覆盖率、把未覆盖行压缩为 `12-18, 44` 区间，并按「未覆盖行数 × 未覆盖比例」风险分排序；`--min-coverage` 可对单文件设阈值，低于阈值返回 1。
