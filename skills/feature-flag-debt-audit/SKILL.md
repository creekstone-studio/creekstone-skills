---
name: feature-flag-debt-audit
version: 1.0.0
display_name_en: "Feature Flag Debt Audit"
displayName: "特性开关陈欠清理清单"
description: "Feature flag debt auditor for engineering teams cleaning up stale flags. Use when you need to review a flag register for flags that are stale, permanent, ownerless, old or no longer evaluated by any request. Reads a CSV register offline with the Python standard library and ranks flags by a weighted debt score with cleanup candidates as text or JSON."
description_en: "Rank feature flags by staleness, ownership and zero usage to build a cleanup list."
examples_en:
- "Which feature flags are stale and safe to remove?"
- "Audit our feature flag register for debt"
- "Find ownerless and permanently on flags"
triggers:
- feature flag cleanup
- flag debt audit
- stale flags
- flag lifecycle
- technical debt flags
slug: feature-flag-debt-audit
summary: "按开关年龄、最后评估时间、负责人和使用次数生成清理优先级清单。"
tags: [feature-flags, tech-debt, cleanup, audit, csv]
license: MIT
---

# Feature Flag Debt Audit

Scores each flag using its age, days since last evaluation, ownership and usage count. Flags not evaluated for more than the stale threshold, flags with no owner, zero-usage flags older than 30 days, flags declared permanent and flags older than the maximum age each produce findings with a severity and a weighted debt score. Zero-usage flags are listed separately as cleanup candidates.

## When to use

- A monthly or quarterly flag cleanup session.
- Finding flags that can be removed to simplify code paths.
- Checking for ownerless flags before a release audit.

## Usage

```bash
python3 scripts/flag_debt.py flags.csv
python3 scripts/flag_debt.py flags.csv --as-of 2026-12-26 --stale-days 90
python3 scripts/flag_debt.py flags.csv --json
```

## Output

`flags` is sorted by debt score with findings per flag; `cleanup_candidates` lists zero-usage flag keys.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Uses the register snapshot you provide, not live flag-evaluation telemetry. It cannot prove that removing a flag is safe, only that it looks like debt worth removing.

## 中文速览

按开关年龄、最后评估时间、负责人和使用次数生成清理优先级清单。
