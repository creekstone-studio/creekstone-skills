---
name: diff-review-risk-audit
version: 1.0.0
display_name_en: "Code Review Diff Risk Audit"
displayName: "代码审查 Diff 风险分级"
description: "Code review diff risk audit for git pull requests and agent changes. Use when reviewing a unified diff before merging, or when you need a deterministic risk checklist alongside an LLM code review. Scores sensitive paths, deletion-heavy hunks, oversized changes, new TODO markers, dangerous literals, test deletions and missing tests. Reads a diff file or stdin offline with the Python standard library and emits a structured JSON report with per-file risk levels and review actions."
description_en: "Deterministic code review risk audit for unified diffs with a merge checklist."
examples_en:
- "Audit this git diff for code review risk before merging"
- "Check a pull request diff for sensitive paths and dangerous literals"
- "Generate a review checklist from a unified diff offline"
triggers:
- code review
- diff audit
- pull request review
- merge risk
- review checklist
slug: diff-review-risk-audit
summary: "对 git diff 做确定性风险分级，输出 code review 核查清单。"
tags: [code-review, git, diff, security, ci]
license: MIT
---

# Code Review Diff Risk Audit

A deterministic, read-only companion to LLM-driven code review. While a conversational reviewer reasons about intent, this tool checks facts that are easy to miss in a large diff: which sensitive files changed, whether deletions dominate a hunk, whether unsafe literals were introduced, and whether tests accompanied the change.

## Risk rules

| code | severity | meaning |
|---|---|---|
| `R001` | HIGH | Sensitive or high-impact path changed (`.env`, credentials, migrations, CI workflows, auth, billing, lockfiles, Dockerfiles) |
| `R002` | MEDIUM | Single file changes more than `--max-lines` lines (default 400) |
| `R003` | HIGH | Deletion-dominated change (>50% removed across at least 10 lines) |
| `R004` | MEDIUM | New unresolved marker added in added lines |
| `R005` | HIGH | Dangerous literal added (`eval`, `exec`, `shell=True`, `innerHTML`, hardcoded secret, private key, `chmod 777`, `curl | sh`) |
| `R006` | MEDIUM | Test file modified with deletions |
| `R007` | LOW | Lock file changed |
| `R008` | LOW | Source code changed with no test file in the diff |

The overall level is `HIGH` if any HIGH finding exists, `MEDIUM` if any MEDIUM finding exists, `LOW` for LOW-only findings, and `CLEAN` otherwise. A `checklist` array is generated from the codes actually triggered.

## When to use

- Before merging a pull request, especially one produced by an AI coding agent.
- In CI as a deterministic gate that does not call an LLM or need network access.
- When you want a fast second opinion on a large or scary diff.

## Usage

```bash
python3 scripts/diff_risk.py changes.diff
python3 scripts/diff_risk.py changes.diff --max-lines 200 --json
git diff main...HEAD | python3 scripts/diff_risk.py --stdin --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | clean diff with no findings |
| 1 | at least one risk finding |
| 2 | missing file, empty input or no `diff --git` header |

## Limits

This tool parses unified diff headers and added/removed lines; it does not execute code, resolve callers, or understand semantic intent. A clean result means no rule matched, not that the change is correct.

## 中文速览

面向 code review 场景的离线 diff 风险分级器：检出敏感路径、大范围删除、危险字面量、测试删除与缺测试伴随变更，输出逐文件风险等级、finding 列表和 merge 核查清单；支持文件、`--stdin` 与 `--json`，退出码 0/1/2 可接 CI。
