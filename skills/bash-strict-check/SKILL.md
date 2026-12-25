---
name: bash-strict-check
version: 1.0.0
display_name_en: "Bash Strict Check"
displayName: "Shell 脚本严格模式与危险写法检查器"
description: "Check shell scripts before running or merging them. Detects missing strict mode, unquoted variable expansions, eval usage, recursive force-delete on variables or root paths, remote downloads piped into a shell, bare glob deletes, unquoted command substitution in tests, deprecated backticks and bashisms inside POSIX sh scripts. Pure standard library, read-only, with JSON output."
description_en: "Static shell script audit for strict mode, unquoted variables and unsafe commands."
examples_en:
- "Check my deploy.sh for unsafe shell patterns before running it"
- "Does this script use strict mode and quote all variables?"
- "Audit all shell scripts in this directory for eval and rm -rf risks"
triggers:
- shell script check
- bash lint
- strict mode check
- shell safety audit
slug: bash-strict-check
summary: "静态检查 Shell 脚本：strict mode、未引号变量、eval、递归强删与管道执行远程脚本。"
tags: [bash, shell, security, lint]
license: MIT
---

# Bash Strict Check

A read-only, offline static checker for POSIX sh and Bash scripts. It needs no shellcheck binary and no third-party packages. Nine rules cover `B001` missing `set -euo pipefail`, `B002` unquoted variable expansion, `B003` `eval`, `B004` `rm -rf` against variables or root-like paths, `B005` `curl`/`wget` piped into a shell, `B006` recursive delete with an unscoped glob, `B007` unquoted command substitution inside `[ ]`, `B008` backtick substitution and `B009` `[[ ]]` bashisms in a `#!/bin/sh` file.

## When to use

- Before executing an unfamiliar install or deploy script.
- In CI for a quick safety gate on shell scripts in a pull request.
- When hardening legacy scripts toward strict mode.

## Usage

```bash
python3 scripts/bash_check.py deploy.sh
python3 scripts/bash_check.py scripts/ --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings |
| 1 | at least one finding |
| 2 | path not found |

## Limits

This is a line-oriented static analyzer, not a full shell parser: here-documents, function-local scope and `set -u` guarantees are not tracked. A finding is a risk to review, not proof of a bug; variables deliberately holding multiple words or glob patterns will trigger `B002`.

## 中文速览

离线静态检查 Shell 脚本：strict mode、未引号变量、`eval`、`rm -rf` 变量/根路径、`curl|sh`、裸通配符删除、反引号与 POSIX sh 的 `[[ ]]` 用法；只读、零依赖、支持 `--json` 与 CI 退出码。
