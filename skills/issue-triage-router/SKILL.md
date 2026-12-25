---
name: issue-triage-router
version: 1.0.0
display_name_en: "Issue Triage Router"
displayName: "工单分类与分诊路由"
description: "Issue triage router for bug reports, feature requests and security reports. Use when an inbox of GitHub issues needs consistent labels, priority and team routing, or when checking whether a report has enough information to act on. Applies transparent keyword rules to classify category and P0-P3 priority, flags missing reproduction steps, environment and expected/actual behavior, and redacts emails, phone numbers, IPs and tokens before output. Offline, read-only and standard library only."
description_en: "Rule-based issue triage router with priority, labels, routing and privacy redaction."
examples_en:
- "Triage this bug report and suggest labels and priority"
- "Route a security issue to the right team and check for missing repro steps"
- "Redact personal details from an issue before sharing it"
triggers:
- triage
- issue triage
- bug report
- priority labels
- ticket routing
slug: issue-triage-router
summary: "规则化分类、定级、补全检查并脱敏 issue 文本。"
tags: [triage, issues, support, privacy]
license: MIT
---

# Issue Triage Router

A deterministic first pass over an issue or ticket. It does not guess from history or call an external model; it applies auditable keyword rules to produce a category, a P0-P3 priority, a route team, labels, and a checklist of missing details.

## Categories and priority

Categories: `security`, `bug`, `performance`, `build-ci`, `docs`, `feature`, `question`, or `uncategorized`. Each category maps to a suggested route team (`security`, `engineering`, `devops`, `documentation`, `product`, `support`, or `triage`).

- `P0`: outage, production, data loss, security vulnerability, or explicit `p0`.
- `P1`: urgent, critical, blocked, crash, or regression.
- `P3`: cosmetic, typo, question, or documentation-only.
- `P2`: everything else.

Missing reproduction steps, environment/version, or expected/actual behavior are reported as `T001`-`T003` for bug, security, performance and feature reports. If any email, phone number, IPv4 address or token is detected, `T004` is raised and the sanitized text is emitted with `[REDACTED_*]` markers.

## When to use

- Normalizing a backlog of incoming issues.
- Checking a report before asking the reporter for more information.
- Sanitizing an issue body before pasting it into a public channel.

## Usage

```bash
python3 scripts/issue_triage.py issue.txt
python3 scripts/issue_triage.py --title "Crash on login" --body "Steps to reproduce..." --json
cat issue.txt | python3 scripts/issue_triage.py --stdin --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | low priority with no findings |
| 1 | P0/P1 priority or at least one triage finding |
| 2 | empty input or unreadable file |

## Limits

Rules are English-keyword based and intentionally simple so every decision can be inspected. It does not deduplicate against existing issues or query project history.

## 中文速览

离线工单分诊路由器：按可审计关键词规则输出 category、P0–P3 优先级、建议团队与标签，检查复现步骤/环境/期望实际结果是否缺失，并自动脱敏邮箱、手机号、IP 与令牌；支持文件、`--title/--body`、`--stdin` 与 `--json`。
