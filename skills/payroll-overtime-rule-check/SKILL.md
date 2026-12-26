---
name: payroll-overtime-rule-check
version: 1.0.0
display_name_en: "Payroll Overtime Rule Check"
displayName: "排班工时与加班倍率复核器"
description: "Payroll overtime rule checker for HR and payroll teams. Use when you need to recompute shift pay from timesheet rows with workday, rest-day and holiday multipliers and flag long shifts or weekly overtime. Reads a CSV with dates, hours, day types and hourly rates offline using only the Python standard library, and emits per-employee totals plus a JSON report."
description_en: "Recompute shift pay with overtime multipliers and flag suspicious timesheets."
examples_en:
- "Recheck overtime pay for these timesheet rows"
- "Flag shifts longer than 16 hours in the roster"
- "Recalculate holiday and rest-day pay multipliers"
triggers:
- overtime calculation
- shift pay check
- payroll timesheet audit
- holiday pay multiplier
- weekly overtime
slug: payroll-overtime-rule-check
summary: "按工作日 1.5 倍、休息日 2 倍、节假日 3 倍重算工时薪酬并标出超时班次与周工时超限。"
tags: [payroll, hr, overtime, timesheet, csv]
license: MIT
---

# Payroll Overtime Rule Check

Applies a simple, configurable rule set: on workdays the first eight hours are regular and the rest are paid at 1.5x, rest-day hours at 2x and holiday hours at 3x. It also reports workday hours above the weekly limit per ISO week, rows with an unknown day type and shifts longer than sixteen hours.

## When to use

- Checking a temporary-staff timesheet before payroll closes.
- Spotting shifts that may breach working-time limits.
- Auditing overtime totals per employee for a pay period.

## Usage

```bash
python3 scripts/overtime_rules.py shifts.csv
python3 scripts/overtime_rules.py shifts.csv --daily 8 --weekly 40 --json
python3 scripts/overtime_rules.py shifts.csv --weekly 44
```

## Output

Each employee entry has regular and overtime hours, regular pay, overtime pay and total pay, plus `weekly_over_limit`; `flags` lists bad rows.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

The multipliers and limits are inputs, not legal advice. The tool does not read collective agreements or apply country-specific rounding and social-insurance rules.

## 中文速览

按工作日 1.5 倍、休息日 2 倍、节假日 3 倍重算工时薪酬并标出超时班次与周工时超限。
