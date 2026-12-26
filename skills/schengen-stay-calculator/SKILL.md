---
name: schengen-stay-calculator
version: 1.0.0
display_name_en: "Schengen Stay Calculator"
displayName: "申根 90/180 天停留合规计算器"
description: "Schengen 90/180 day stay calculator for travel coordinators and frequent travellers. Use when you need to check travel history against the rule that allows at most 90 days in any rolling 180-day window and see remaining days as of a chosen date. Expands stay intervals with the Python standard library, fully offline, and reports overstays as text or JSON."
description_en: "Check stays against the Schengen 90-days-in-180-days rule and report overstays."
examples_en:
- "Check my Schengen stay against the 90/180 rule"
- "How many Schengen days do I have left?"
- "Did these trips overstay the 90 day allowance?"
triggers:
- schengen 90 180
- schengen stay calculator
- 90 180 rule
- overstay check
- travel days calculator
slug: schengen-stay-calculator
summary: "按 90/180 天滚动窗口计算申根区停留天数、超期天数与剩余可用天数。"
tags: [travel, schengen, compliance, dates, csv]
license: MIT
---

# Schengen Stay Calculator

Expands every stay into calendar days and slides a 180-day window over the sorted set of present days. The maximum number of days inside any 180-day window is compared with the limit of 90, and any excess is reported with the window ending date. It also reports days used and remaining in the current 180-day window ending at the as-of date.

## When to use

- Checking a traveller's history before booking the next Schengen trip.
- Explaining why a border officer counted previous visits.
- Preparing a short leave allowance report for an expatriate.

## Usage

```bash
python3 scripts/schengen_stay.py stays.csv
python3 scripts/schengen_stay.py stays.csv --as-of 2026-12-26 --json
python3 scripts/schengen_stay.py stays.csv --window 180 --limit 90
```

## Output

`people` lists days present, max days in any window, window ending date, remaining days and overstay details per person.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Counts calendar days inclusively by entry and exit date and assumes both trigger the day count. It does not know residence permits, visas, national exceptions or EU/Schengen internal border rules.

## 中文速览

按 90/180 天滚动窗口计算申根区停留天数、超期天数与剩余可用天数。
