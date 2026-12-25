---
name: secret-leak-scanner
version: 1.0.0
display_name_en: "Secret Leak Scanner"
displayName: "硬编码密钥扫描器"
description: "Scan a project for hard-coded secrets before you commit or open a pull request. Detects AWS access keys, GitHub and Slack tokens, Google API keys, Stripe live keys, private key blocks, JWTs, webhook URLs, OpenAI-style keys and generic password or token assignments. Prints file, line, rule and severity with redacted matches; offline and read-only."
description_en: "Offline regex scanner for hard-coded API keys, tokens, private keys and password assignments."
examples_en:
- "Scan this repo for leaked API keys before I push"
- "Did I accidentally commit a private key anywhere?"
- "Find hard-coded passwords in my project"
triggers:
- secret scan
- leaked api key
- hardcoded password
- credential leak
- pre-commit scan
slug: secret-leak-scanner
summary: "离线扫描目录里的硬编码密钥：云密钥、令牌、私钥块、JWT 与通用赋值，命中只显示脱敏片段。"
tags: [security, secrets, pre-commit, scanner]
license: MIT
---

# Secret Leak Scanner

A read-only, offline scanner for hard-coded credentials in working-tree files. It applies a fixed set of high-signal rules: AWS access key IDs, GitHub personal access tokens, Slack tokens and webhooks, Google API keys, Stripe live keys, PEM private key headers, JWTs, OpenAI-style keys and generic `api_key` / `secret` / `token` / `password` assignments. Findings include rule name, severity, file path, line number and a redacted preview so you can triage without copying the secret itself.

## When to use

- Before committing, pushing or opening a pull request from a machine.
- You inherited a repository and want a quick first pass over configuration and source files.
- You want severity-sorted output to fail a local check script.

## Usage

```bash
# scan current directory
python3 scripts/scan_secrets.py .

# JSON output for tooling
python3 scripts/scan_secrets.py src config --json

# skip extra folders and large files
python3 scripts/scan_secrets.py . --exclude node_modules,dist,fixtures --max-size 512
```

Binary files, lockfiles, common build folders and files above `--max-size` KB (default 1024) are skipped.

## Output

Plain mode prints counts per severity and one line per finding. `--json` returns `files_scanned`, `total`, `summary` and the `findings` array.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings |
| 1 | one or more findings |
| 2 | usage error |

## Limits

Regex and entropy heuristics always trade false positives for false negatives: this catches common shapes, not every credential format, and it does not scan git history, binaries or archives. Rotate any secret it finds; deleting the line is not enough.

## 中文速览

提交前扫描硬编码密钥：云密钥、GitHub/Slack 令牌、私钥块、JWT、通用密码赋值；输出文件、行号、规则和严重级别，命中内容自动脱敏。只读离线，退出码 1 可接入本地检查。
