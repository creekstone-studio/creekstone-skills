---
name: shift-coverage-gap-map
version: 1.0.0
display_name_en: "Shift Coverage Gap Map"
displayName: "班次最低人力覆盖核对器"
description: "Shift coverage gap mapper for operations and scheduling supervisors. Use when you need to compare required versus assigned headcount for every shift in a roster and flag understaffed windows, overstaffing, invalid times and rest-period violations. Parses a CSV roster offline with the Python standard library and outputs a per-shift gap map as text or JSON."
description_en: "Compare required versus assigned headcount per shift and flag coverage gaps."
examples_en:
- "Which shifts are understaffed this week?"
- "Check the roster for rest-time violations"
- "Map staffing gaps across all shifts"
triggers:
- shift coverage gap
- roster coverage check
- understaffed shift
- headcount gap
- rest period violation
slug: shift-coverage-gap-map
summary: "从排班表算出每个班次的人力缺口与最小休息间隔违规。"
tags: [scheduling, workforce, roster, coverage, csv]
license: MIT
---

# Shift Coverage Gap Map

Compares `required_staff` with `assigned_staff` for each shift, computes the signed gap and flags understaffed and overstaffed shifts, short shifts and shifts longer than sixteen hours. When the optional `employee` column contains semicolon-separated names it also checks each person's consecutive shifts for overlap and for rest below the configured minimum.

## When to use

- Weekly roster review before publishing the schedule.
- Mapping which time windows lack minimum coverage.
- Catching accidental overlapping assignments for one employee.

## Usage

```bash
python3 scripts/coverage_gap.py roster.csv
python3 scripts/coverage_gap.py roster.csv --min-rest 11 --json
python3 scripts/coverage_gap.py roster.csv --json
```

## Output

`shifts` lists required, assigned, gap and flags; `understaffed_shifts` and `total_missing_staff` aggregate the gaps; `rest_violations` lists overlapping or short-rest assignments.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Coverage is evaluated per shift record, not by continuous minute-level simulation across overlapping shift definitions. It does not check skills or certifications required for a post.

## 中文速览

从排班表算出每个班次的人力缺口与最小休息间隔违规。
