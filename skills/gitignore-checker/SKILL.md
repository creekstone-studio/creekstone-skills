---
name: gitignore-checker
version: 1.0.0
display_name_en: "Gitignore Checker"
displayName: ".gitignore 覆盖与路径检查器"
description: "Check whether a .gitignore covers common secrets, build artifacts and local caches, and test specific paths against its rules before you commit. Supports negation, anchored rules, directory-only rules and glob patterns, then prints coverage gaps and per-path ignore status. Works offline on any repository."
description_en: "Audit .gitignore coverage for secrets and build artifacts, and test paths against its rules."
examples_en:
- "Is my .gitignore missing any secret or build artifact patterns?"
- "Will .env.production be ignored by this repository?"
- "Check my gitignore rules before I commit"
triggers:
- gitignore checker
- is path ignored
- audit gitignore
- untracked secrets
slug: gitignore-checker
summary: "检查 .gitignore 是否漏掉密钥、构建产物与日志，并测试指定路径是否真的会被忽略。"
tags: [git, gitignore, security, repository]
license: MIT
---

# Gitignore Checker

A read-only auditor for `.gitignore` files. It checks coverage of 16 high-signal patterns — `.env` files, private keys, credential JSON, `node_modules`, `dist`, `__pycache__`, logs and local caches — and can test arbitrary paths against the rule set. Rule evaluation supports comments, `!` negation, anchored `/` prefixes, trailing `/` directory rules, `*`, `?`, character classes and `**` segments.

## When to use

- Before the first commit of a new repository, to confirm secrets and build output are ignored.
- After a near-miss where a local `.env` or key file showed up in `git status`.
- When you want to know whether a specific generated path would be ignored without touching the working tree.

## Usage

```bash
# audit coverage of the default .gitignore
python3 scripts/gitignore_check.py --root .

# test specific paths and emit machine-readable output
python3 scripts/gitignore_check.py --root . --check .env.production dist/app.js src/main.py --json

# point at a custom ignore file
python3 scripts/gitignore_check.py --gitignore /path/to/.gitignore --check secrets.json
```

## Output

Plain mode prints total rule count, covered/gap counts and one `IGNORED` or `TRACKED` line per checked path. `--json` returns `rule_count`, `covered`, `coverage_gaps`, `checked` and `findings`.

## Exit codes

| code | meaning |
|---|---|
| 0 | no coverage gaps and every checked path is ignored |
| 1 | at least one coverage gap or checked path is not ignored |
| 2 | missing `.gitignore` or bad arguments |

## Limits

This is a rule-pattern evaluator, not `git check-ignore`: it does not consult nested `.gitignore` files, `.git/info/exclude` or global excludes, and it ignores sparse-checkout and assume-unchanged flags. For a definitive answer about a tracked file, still run `git check-ignore -v`.

## 中文速览

只读检查 `.gitignore` 是否覆盖 `.env`、私钥、构建产物与缓存等 16 类高危模式，并逐个测试指定路径是否会被忽略；支持 `!` 否定、锚定、目录限定与 glob 规则，退出码 1 表示有缺口或路径未被忽略。
