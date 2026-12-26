---
name: haccp-ccp-log-gap
version: 1.0.0
display_name_en: "HACCP CCP Log Gap"
displayName: "HACCP 关键控制点记录缺口核对器"
description: "HACCP critical control point log auditor for food safety and quality teams. Use when you need to check CCP monitoring logs for out-of-limit readings and missing check intervals against each control point's limit range and required frequency. Reads two CSV files offline with the Python standard library and reports violations, gaps and control points without logs as text or JSON."
description_en: "Audit HACCP CCP logs for out-of-limit values and missing check intervals."
examples_en:
- "Check these CCP logs for out-of-limit readings"
- "Which critical control points missed their check interval?"
- "Audit HACCP monitoring records for gaps"
triggers:
- haccp ccp log
- critical control point
- ccp deviation
- food safety log audit
- monitoring interval gap
slug: haccp-ccp-log-gap
summary: "检查关键控制点日志的超限读数与记录间隔缺口。"
tags: [food-safety, haccp, quality, audit, csv]
license: MIT
---

# HACCP CCP Log Gap

Loads critical control point definitions with minimum and maximum limits and a required check interval. For every log row it flags values outside the limit as `out_of_limit` with direction; for each control point it measures the time between consecutive log records and reports intervals longer than required, plus control points with no log rows and rows pointing at unknown control point IDs.

## When to use

- Daily verification of CCP monitoring records.
- Preparing for a food safety audit or customer inspection.
- Spotting a missed monitoring shift before it becomes a deviation report.

## Usage

```bash
python3 scripts/ccp_gap.py ccps.csv logs.csv
python3 scripts/ccp_gap.py ccps.csv logs.csv --json
python3 scripts/ccp_gap.py ccps.csv logs.csv
```

## Output

`out_of_limit` lists violating readings, `interval_gaps` lists missing checks with hours elapsed, `ccps_without_logs` lists silent control points.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

It checks recorded values and timestamps, not whether measurements were taken correctly or whether a corrective action was performed. Timestamps are compared as local wall-clock values.

## 中文速览

检查关键控制点日志的超限读数与记录间隔缺口。
