---
name: tax-residency-days-check
version: 1.0.0
display_name_en: "Tax Residency Days Checker"
displayName: "跨境税务居民停留天数核对器"
description: "Tax residency days checker for expatriate payroll and international tax teams. Use when you need to count days present per person, country and calendar year from travel records and flag anyone at or above a residency threshold such as 183 days. Parses CSV stay ranges offline using only the Python standard library and reports tie-breaker review candidates in JSON."
description_en: "Count days present per person, country and year and flag residency threshold breaches."
examples_en:
- "Count tax residency days from these travel records"
- "Who stayed over 183 days in one country this year?"
- "Check expatriate presence days for treaty tie-breakers"
triggers:
- tax residency days
- 183 day rule
- expat presence days
- stay day counter
- tie breaker review
slug: tax-residency-days-check
summary: "按人员、国家、年度统计停留天数并标出超过 183 天阈值的记录与平局规则复核名单。"
tags: [tax, payroll, expat, compliance, csv]
license: MIT
---

# Tax Residency Days Checker

Expands each stay interval (inclusive of both dates) into calendar days and counts unique days per person, country and year. Any count at or above the threshold is flagged, and when one person crosses the threshold in two or more countries in the same year the tool emits a tie-breaker review entry listing the standard treaty tests.

## When to use

- Expat payroll checks before filing cross-border tax returns.
- Reviewing a year of travel records for 183-day threshold breaches.
- Preparing a short list of people who need treaty tie-breaker analysis.

## Usage

```bash
python3 scripts/residency_days.py stays.csv
python3 scripts/residency_days.py stays.csv --threshold 183 --json
python3 scripts/residency_days.py stays.csv --threshold 90 --json
```

## Output

`countries` holds person, country, year, days and `over_threshold`; `tie_breaker_review` lists multi-country cases; `row_errors` reports bad dates.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

This is a day-counting helper, not tax advice. It does not evaluate tax home, permanent establishment, or the full tie-breaker facts of any specific treaty.

## 中文速览

按人员、国家、年度统计停留天数并标出超过 183 天阈值的记录与平局规则复核名单。
