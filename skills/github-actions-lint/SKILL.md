---
name: github-actions-lint
version: 1.0.0
display_name_en: "GitHub Actions Lint"
displayName: "GitHub Actions 工作流检查器"
description: "Lint GitHub Actions workflow YAML before pushing a CI change. Flags actions that are not pinned to a version tag or commit SHA, floating main/master refs, missing job timeout-minutes, permissions: write-all, echoing secrets expressions in run steps, pull_request_target checkout risks and missing concurrency groups. Works offline with no YAML library."
description_en: "Offline GitHub Actions workflow linter for unpinned actions, secret leaks and over-broad permissions."
examples_en:
- "Check my GitHub Actions workflow for security issues"
- "Are all actions pinned to a version or SHA?"
- "Lint .github/workflows before I push"
triggers:
- github actions lint
- workflow check
- actions security
- pin action version
slug: actions-workflow-check
summary: "检查 workflow：action 未锁版本或跟浮动分支、缺超时、write-all 权限、run 中打印 secrets。"
tags: [github-actions, ci, security, linter]
license: MIT
---

# GitHub Actions Lint

A static security and hygiene checker for GitHub Actions workflow files. It scans `.github/workflows/*.yml` or a single file and reports: `A001` an action ref that is not a numeric version tag or 40-character SHA, `A002` a floating branch such as `@main`, `A003` missing `timeout-minutes`, `A004` `permissions: write-all`, `A005` a `run` step that echoes or prints a `${{ secrets.* }}` expression, `A006` `pull_request_target` combined with checkout, and `A007` no `concurrency` group.

## When to use

- Before merging a new or edited workflow file.
- When auditing CI for supply-chain pinning and secret exposure.
- In a pre-commit hook or lightweight CI job that cannot install extra packages.

## Usage

```bash
# lint every workflow in .github/workflows
python3 scripts/actions_lint.py .github/workflows

# lint one file, fail on warnings, JSON output
python3 scripts/actions_lint.py .github/workflows/ci.yml --strict --json
```

## Output

Plain mode prints file/line, severity, rule code and message. `--json` returns `files`, `errors`, `warnings` and per-file `results`.

## Exit codes

| code | meaning |
|---|---|
| 0 | no errors (warnings allowed unless `--strict`) |
| 1 | at least one error, or a warning under `--strict` |
| 2 | no workflow files found |

## Limits

Line-oriented detection does not build a full YAML AST: multiline block scalars, reusable composite actions and job-level `permissions` inheritance are not resolved semantically. It catches common high-signal mistakes, not every workflow misconfiguration.

## 中文速览

离线检查 GitHub Actions 工作流：action 未 pin 到版本/SHA、跟 `@main` 浮动分支、缺 `timeout-minutes`、`permissions: write-all`、`run` 中打印 `${{ secrets.* }}`、`pull_request_target` 检出风险与缺 `concurrency`；退出码 1 可阻断不安全 CI 变更。
