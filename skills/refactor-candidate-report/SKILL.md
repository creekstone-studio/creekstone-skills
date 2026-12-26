---
name: refactor-candidate-report
version: 1.0.0
display_name_en: "Refactor Candidate Report"
displayName: "重构候选排序报告"
description: "Refactor candidate ranker for engineers planning cleanup work. Use when you need to rank source files as refactoring candidates by code lines, longest function length, parameter count, branch density and TODO markers. Scans Python and JavaScript or TypeScript files offline with the Python standard library and prints a scored list as text or JSON."
description_en: "Rank refactoring candidates by file size, longest function, parameters, branches and TODOs."
examples_en:
- "Rank our files as refactor candidates"
- "Which file has the longest function and most branches?"
- "Refactor planning report for the src directory"
triggers:
- refactor candidates
- refactor report
- long function
- code complexity ranking
- cleanup list
slug: refactor-candidate-report
summary: "按文件大小、最长函数、参数个数、分支密度与 TODO 数给源代码打分，输出最该先重构的文件排名。"
tags: [refactor, code-quality, metrics, python, javascript]
license: MIT
---

# Refactor Candidate Report

Walks a source tree, skipping vendor and build directories, measures each file with regex-based function detection, and computes a weighted score: code lines, three times the longest function, twice the branch count, five times TODO markers and four times the max parameter count.

## When to use

- Deciding which file to refactor first.
- Before a sprint focused on code quality.
- Tracking whether a large legacy file is still growing.

## Usage

```bash
python3 scripts/refactor_candidates.py src
python3 scripts/refactor_candidates.py src --top 5 --threshold 150
python3 scripts/refactor_candidates.py . --json
```

## Output

Each candidate has score, lines, code_lines, longest_function, longest_function_lines, max_params, branches, todos and path.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Scores are regex-based heuristics, not AST analysis; generated code, vendored files and minified bundles should be excluded before running. Run it on one package at a time so rankings stay comparable across runs.

## 中文速览

按文件大小、最长函数、参数个数、分支密度与 TODO 数给源代码打分，输出最该先重构的文件排名。
