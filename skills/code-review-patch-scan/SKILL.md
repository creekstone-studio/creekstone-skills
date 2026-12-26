---
name: code-review-patch-scan
version: 1.0.0
display_name_en: "Code Review Patch Scan"
displayName: "补丁审查风险扫描器"
description: "Code review risk scanner for developers and reviewers. Use when you need to scan a unified diff before code review and flag large changes, debug residue such as console.log or print, conflict markers, secret-looking assignments, sensitive files, missing tests and manifest lockfile drift. Reads a git diff offline with the Python standard library and returns per-file findings as text or JSON with exit codes for CI."
description_en: "Scan a unified diff before code review for debug residue, secrets, conflict markers and missing tests."
examples_en:
- "Scan this diff before code review"
- "Check our pull request patch for debug prints and missing tests"
- "Code review preflight on change.diff"
triggers:
- code review
- review diff
- patch risk scan
- debug statements in diff
- pre-review checklist
slug: code-review-patch-scan
summary: "读 unified diff，在人工 review 前先扫出大改动、调试残留、冲突标记、疑似密钥、缺测试与清单/锁文件漂移。"
tags: [code-review, diff, static-analysis, ci, python]
license: MIT
---

# Code Review Patch Scan

Parses the diff by file, counts added and removed lines and applies nine review rules from R001 to R008. It reports per-file findings with severity so a reviewer can triage the risky parts first instead of reading every hunk.

## When to use

- Before requesting review on a large branch.
- As a CI step on pull requests in repositories without review bots.
- Spotting debug prints and TODO markers that slipped into a patch.

## Usage

```bash
python3 scripts/review_risk.py change.diff
python3 scripts/review_risk.py change.diff --json
python3 scripts/review_risk.py change.diff --max-lines 200 --json
```

## Output

`findings` lists rule, severity, target and message; `stats` counts files and changed lines; `by_severity` totals HIGH, MEDIUM and LOW.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Works on unified diff text only; it cannot judge logic correctness and does not fetch repository context. Binary diffs and pure renames are ignored.

## 中文速览

读 unified diff，在人工 review 前先扫出大改动、调试残留、冲突标记、疑似密钥、缺测试与清单/锁文件漂移。
