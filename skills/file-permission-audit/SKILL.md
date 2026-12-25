---
name: file-permission-audit
version: 1.0.0
display_name_en: "File Permission Audit"
displayName: "文件权限安全审计器"
description: "Audit file permissions in a project before deployment or handover. Flags world-writable files, setuid/setgid bits, sensitive files such as .env or private keys that are readable by group or others, and executable scripts missing a shebang. Skips .git, node_modules and virtualenvs, and runs offline using only the Python standard library."
description_en: "Offline permission audit for world-writable files, exposed secrets and setuid bits."
examples_en:
- "Are any files world-writable or accidentally executable?"
- "Check permissions on .env and private key files before deploy"
- "Audit setuid bits and script shebangs in this directory"
triggers:
- file permission audit
- check chmod
- world writable files
- setuid scan
slug: file-permission-audit
summary: "检查项目中的 world-writable、setuid/setgid、密钥文件过宽权限与缺 shebang 的可执行脚本。"
tags: [security, permissions, unix, audit]
license: MIT
---

# File Permission Audit

A read-only filesystem permission check for Unix-style projects. It walks a directory with `lstat` (so symlinks are never followed) and reports four rule classes: `P001` world-writable files, `P004` setuid or setgid bits, `P002` sensitive files — `.env`, `*.pem`, `*.key`, `id_rsa`, `credentials.json`, `.npmrc`, `.netrc` — with any group/other permission bits, and `P003` executable `.sh`/`.py` scripts whose first two bytes are not `#!`. Common generated directories (`.git`, `node_modules`, `__pycache__`, `.venv`, `dist`, `build`) are skipped by default.

## When to use

- Before packaging a release or copying a project onto a shared host.
- After a container or CLI reports a secret file as too permissive.
- When auditing inherited scripts for unexpected setuid/world-writable bits.

## Usage

```bash
# audit the current directory
python3 scripts/perm_audit.py --root .

# fail on warnings too, skip an extra directory, JSON output
python3 scripts/perm_audit.py --root . --skip fixtures --strict --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no errors (warnings allowed unless `--strict`) |
| 1 | at least one error, or a warning under `--strict` |
| 2 | `--root` is not a directory |

## Limits

This checks mode bits only, not file ownership, ACLs, SELinux contexts or Windows NTFS permissions. Permission requirements differ by deployment environment, so treat the findings as a hygiene checklist rather than a universal pass/fail standard.

## 中文速览

只读审计目录权限：world-writable、setuid/setgid、`.env`/私钥等敏感文件 group/other 可读、可执行脚本缺 shebang；用 `lstat` 不跟随符号链接，默认跳过 `.git`/`node_modules`/虚拟环境，error 级命中返回 1。
