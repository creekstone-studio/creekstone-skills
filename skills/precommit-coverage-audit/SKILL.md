---
name: precommit-coverage-audit
version: 1.0.0
display_name_en: "Pre-Commit Hook Coverage Audit"
displayName: "Pre-commit 防护覆盖率审计"
description: "Pre-commit hook coverage audit for repositories. Use when setting up or reviewing a pre-commit configuration, checking whether teammates share the same guards, or finding missing secret-scanning and test hooks before code reaches CI. Inspects .pre-commit-config.yaml, .git/hooks/pre-commit, package.json scripts, Makefile and pyproject.toml, scores coverage across lint, format, secret, test and typecheck, and prints actionable findings plus a starter config. Offline, read-only and standard library only."
description_en: "Offline pre-commit hook coverage score and missing guard report."
examples_en:
- "Check our pre-commit hooks for lint, format, secret and test coverage"
- "Find missing guards before enabling pre-commit for the team"
- "Audit .git/hooks/pre-commit portability and permissions"
triggers:
- pre commit
- pre-commit
- git hooks
- hook audit
- commit guard
slug: precommit-coverage-audit
summary: "审计 lint/format/secret/test/type 五类 pre-commit 防护覆盖。"
tags: [pre-commit, git, hooks, ci]
license: MIT
---

# Pre-Commit Hook Coverage Audit

A quick health check of the guards that run before a commit lands. Local hooks in `.git/hooks` are not shared with teammates, so this tool distinguishes portable configuration from machine-local setup and reports how much of the five-category baseline is actually covered.

## Coverage categories

| category | example tools |
|---|---|
| `lint` | ruff, flake8, eslint, pylint, golangci-lint, clippy |
| `format` | black, prettier, gofmt, isort |
| `secret` | gitleaks, detect-secrets, trufflehog |
| `test` | pytest, jest, vitest, go test, unittest |
| `typecheck` | mypy, pyright, tsc |

Findings: `P001` no shared `.pre-commit-config.yaml`, `P002` local hook exists but is not executable, `P003` a category has no guard in hooks or project scripts. `secret` missing is scored HIGH because leaked credentials are expensive to rotate; other missing categories are MEDIUM.

## When to use

- Bootstrapping a new repository's commit guards.
- Auditing why a bad commit slipped past local checks.
- Checking whether CI-only checks should also run before commit.

## Usage

```bash
python3 scripts/precommit_audit.py --root .
python3 scripts/precommit_audit.py --root . --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | 100% coverage with no findings |
| 1 | at least one missing guard or portability issue |
| 2 | `--root` is not a directory |

## Limits

Detection is keyword-based over hook and script definitions, so a custom wrapper script that does not mention known tool names will not be credited. The starter config printed in `recommended_starter` is a suggestion, never written automatically.

## 中文速览

离线 pre-commit 覆盖率审计：检查共享配置 `.pre-commit-config.yaml`、本地 `.git/hooks/pre-commit` 可执行权限与项目脚本，按 lint/format/secret/test/typecheck 五类打分并给出缺口与起步配置；退出码 1 表示防护不完整。
