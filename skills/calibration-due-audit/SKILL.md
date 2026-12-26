---
name: calibration-due-audit
version: 1.0.0
display_name_en: "Calibration Due Audit"
displayName: "计量器具校准到期台账核对器"
description: "Calibration due date auditor for quality engineers and lab administrators. Use when you need to compute calibration due dates from a CSV instrument register and flag instruments that are overdue, due soon, missing a last-calibrated date or have invalid intervals. Runs fully offline with the Python standard library and prints a sorted due list as text or JSON."
description_en: "Compute calibration due dates and flag overdue or soon-due instruments."
examples_en:
- "Which instruments are overdue for calibration?"
- "Build a calibration due list for the next 30 days"
- "Check our gauge register for missing calibration dates"
triggers:
- calibration due
- instrument calibration
- gauge register
- calibration overdue
- metrology audit
slug: calibration-due-audit
summary: "按上次校准日与周期算到期日，标出逾期、临近到期和缺日期的计量器具。"
tags: [quality, calibration, manufacturing, iso, csv]
license: MIT
---

# Calibration Due Audit

For each instrument the tool adds the calibration interval in days to the last-calibrated date, classifies the row as `OVERDUE`, `DUE_SOON` or `OK` against the as-of date and warn window, and separates rows with a missing or impossible date. Output is sorted by due date so the next calibrations appear first.

## When to use

- Monthly quality review of the calibration schedule.
- Preparing a vendor work order for overdue instruments.
- Checking an ISO audit export for gaps in calibration records.

## Usage

```bash
python3 scripts/calibration_due.py instruments.csv
python3 scripts/calibration_due.py instruments.csv --as-of 2026-12-26 --warn-days 30
python3 scripts/calibration_due.py instruments.csv --json
```

## Output

`instruments` lists due date, days left, status and location; `overdue` and `due_soon` are counts; `row_errors` lists unparseable rows.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Assumes one fixed interval per instrument and calendar days. It does not model grace periods, outsourced calibration turnaround or adjustment results.

## 中文速览

按上次校准日与周期算到期日，标出逾期、临近到期和缺日期的计量器具。
