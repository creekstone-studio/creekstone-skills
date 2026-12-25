---
name: commit-message-lint
version: 1.0.0
display_name_en: "Commit Message Lint"
displayName: "Conventional Commits 提交信息规范检查器"
description: "Validate commit messages against the Conventional Commits specification offline. Accepts a message file, stdin, or the last N commits from the current git repository via read-only git log. Checks allowed types, header length, empty or punctuation-heavy subjects, long body lines and breaking-change markers, with per-commit findings and JSON output."
description_en: "Conventional Commits linter for message files, stdin and read-only git log."
examples_en:
- "Check this commit message against Conventional Commits"
- "Lint the last 10 commits in this repository"
- "Verify that a breaking change uses the exclamation mark or footer"
triggers:
- commit message lint
- conventional commits check
- git commit validation
slug: commit-message-lint
summary: "检查单条提交信息或最近 N 条 git log 的 Conventional Commits 格式。"
tags: [git, commit, lint, conventions]
license: MIT
---

# Commit Message Lint

A read-only Conventional Commits validator using only the Python standard library. It can lint a single message file, piped stdin, or the last N commits of the current repository by calling `git log --format=...` with no writes to git state.

## Rules

| code | severity | meaning |
|---|---|---|
| `C001` | HIGH | missing `type: subject` header |
| `C002` | HIGH | unknown type outside `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert` |
| `C004` | HIGH/MEDIUM | empty subject or header longer than 72 characters |
| `C005` | LOW | capitalized subject or trailing period |
| `C006` | INFO | breaking change flagged with `!:` or `BREAKING CHANGE:` |
| `C007` | LOW | body line longer than 100 characters |

Scope is optional: `feat(api): add timeout` is valid. Exit code 1 is returned only for HIGH findings, so style-level and informational findings do not block a CI gate unless you inspect the JSON.

## When to use

- A local pre-commit or CI check without installing commitlint and Node.js.
- Auditing an existing repository's recent history before preparing a changelog.
- Verifying that breaking changes are explicitly marked.

## Usage

```bash
python3 scripts/commit_lint.py COMMIT_EDITMSG
python3 scripts/commit_lint.py --git-log 10 --json
echo 'fix(parser): handle empty input' | python3 scripts/commit_lint.py -
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no HIGH findings |
| 1 | at least one HIGH finding |
| 2 | unreadable file, invalid `--git-log` value or git log failure |

## Limits

The linter checks format, not semantics: it cannot tell whether `feat` or `fix` is the right type for a change. `--git-log` must be run inside a git work tree with `git` available on PATH.

## 中文速览

离线 Conventional Commits 检查器：支持提交信息文件、stdin 与 `--git-log N` 只读读取最近提交；校验合法 type、标题长度与大小写、正文行宽、破坏性变更 `!:` / `BREAKING CHANGE:` 标记；仅 HIGH 级问题触发退出码 1，支持 `--json`。
