---
name: repo-handoff-brief
version: 1.0.0
display_name_en: "Repository Session Handoff Brief"
displayName: "仓库会话交接简报"
description: "Session handoff brief builder for AI coding agents and human teammates. Use when a coding session ends, when a context window is about to be compacted, or when you need to hand off a repository state without leaking emails, tokens or IP addresses. Collects git status, recent commits, working tree changes, entry documents and open issue markers, redacts sensitive strings, and prints a Markdown brief or a structured JSON report. Fully offline and read-only using only the Python standard library."
description_en: "Sanitized agent handoff brief from git status and open repository tasks."
examples_en:
- "Build a handoff brief for the next agent working in this repo"
- "Summarize uncommitted changes and open TODOs before ending the session"
- "Create a read-only context pack with emails and tokens redacted"
triggers:
- handoff
- session handoff
- agent handoff
- context compaction
- handover brief
slug: repo-handoff-brief
summary: "把仓库状态打包成可脱敏、可继续的 agent 交接简报。"
tags: [handoff, git, context, productivity]
license: MIT
---

# Repository Session Handoff Brief

A read-only generator for the moment a session ends or a context window is compacted. It gathers the facts an incoming agent needs — branch, working tree, recent commits, entry documents, and unresolved markers — and redacts personal or secret-looking strings before printing.

## What it collects

| section | source |
|---|---|
| Branch and working tree | `git status --porcelain` |
| Diff summary | `git diff --stat` |
| Recent commits | `git log -5 --oneline` |
| Entry documents | `README.md`, `SKILL.md`, `CONTRIBUTING.md`, `Makefile` |
| Open markers | `TODO`, `FIXME`, `HACK`, `XXX` in source and docs (capped by `--max-todos`) |

Emails, IPv4 addresses, phone numbers and common token prefixes (`ghp_`, `github_pat_`, `sk-`, `AKIA`) are replaced with `[REDACTED_*]` placeholders in both text and JSON output. Git color codes are disabled so the brief stays clean in logs.

## When to use

- Before compacting a long Claude Code, Codex or Cursor session.
- When passing a repository to another engineer or another agent.
- As a daily end-of-session snapshot in a scripted workflow.

## Usage

```bash
python3 scripts/handoff_brief.py --root .
python3 scripts/handoff_brief.py --root . --json --max-todos 40
python3 scripts/handoff_brief.py --root /path/to/repo > HANDOFF.md
```

## Exit codes

| code | meaning |
|---|---|
| 0 | clean tree with no open markers |
| 1 | uncommitted changes or open markers exist; handoff is needed |
| 2 | `--root` is not a directory |

## Limits

The tool never writes to the repository and never invokes destructive git commands. It scans at most `--max-files * 4` paths for the file index and stops marker scanning at `--max-todos`, so very large monorepos get a bounded brief.

## 中文速览

离线只读的会话交接简报生成器：汇总分支、未提交改动、最近提交、入口文档与待办标记，自动脱敏邮箱/令牌/IP/手机号，输出 Markdown 或 `--json`；有未提交改动或未决项时退出码 1，提示下一任 agent 需要接手。
