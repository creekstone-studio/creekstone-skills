---
name: docs-command-drift-check
version: 1.0.0
display_name_en: "Docs Command Drift Check"
displayName: "文档命令漂移核对器"
description: "Documentation command drift checker for maintainers. Use when you need to check Markdown documentation for commands that reference scripts or paths which no longer exist, and list scripts that no documentation mentions. Scans docs offline against a repository tree with the Python standard library and prints stale references as text or JSON."
description_en: "Check Markdown docs for commands that reference missing script paths and list unmentioned scripts."
examples_en:
- "Check README commands for broken script paths"
- "Find docs that reference deleted scripts"
- "Documentation drift check before a release"
triggers:
- docs command drift
- readme broken command
- documentation staleness
- missing script reference
- docs path check
slug: docs-command-drift-check
summary: "提取 Markdown 命令里的脚本路径并与仓库文件树比对，找出失效路径与从未被任何文档提到的脚本。"
tags: [documentation, markdown, links, cli, maintenance]
license: MIT
---

# Docs Command Drift Check

Parses fenced code blocks line by line, extracts the script paths used in python, bash, node or go run commands plus bare scripts/... paths, and checks each against the repository root and the doc directory. It also flags scripts that exist under the scripts directory but are not referenced by any scanned doc.

## When to use

- After moving or renaming scripts and entry points.
- Before a release, as a docs health check.
- Onboarding docs inherited from an older layout.

## Usage

```bash
python3 scripts/docs_drift.py README.md
python3 scripts/docs_drift.py docs --repo . --json
python3 scripts/docs_drift.py README.md --scripts-dir scripts
```

## Output

`summary` holds doc count, checked paths and unmentioned scripts; `findings` lists rule D001 or D002, severity, file:line and message.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Extracts only script-like paths from fenced blocks; URLs, shell variables, wildcards, inline prose references and non-script assets are ignored.

## 中文速览

提取 Markdown 命令里的脚本路径并与仓库文件树比对，找出失效路径与从未被任何文档提到的脚本。
