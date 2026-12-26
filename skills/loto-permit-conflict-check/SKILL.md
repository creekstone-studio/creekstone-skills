---
name: loto-permit-conflict-check
version: 1.0.0
display_name_en: "Work Permit Conflict Check"
displayName: "作业许可时空冲突检查器"
description: "Work permit conflict checker for plant safety officers and maintenance planners. Use when you need to detect overlapping permits at the same location and missing isolation measures for hot work, confined space, electrical and height work. Reads a permit CSV offline with the Python standard library and reports conflicts and missing measures as text or JSON."
description_en: "Detect overlapping work permits per location and missing isolation measures."
examples_en:
- "Check these work permits for time and location conflicts"
- "Are all hot work permits carrying gas test and fire watch?"
- "Review permit isolations before the maintenance window"
triggers:
- work permit conflict
- hot work isolation
- confined space permit
- permit overlap
- loto check
slug: loto-permit-conflict-check
summary: "检查同一地点的作业许可时间重叠与高温、受限空间、电气、高处作业缺失的隔离措施。"
tags: [safety, permit-to-work, loto, maintenance, csv]
license: MIT
---

# Work Permit Conflict Check

Parses permit ID, work type, location, start and end, then checks two things. First, permits at the same location whose intervals overlap are reported as conflicts, marked `SIMULTANEOUS_CONFLICT` when either is a non-general permit. Second, each work type must carry its required isolation tags: hot work needs `gas_test` and `fire_watch`, confined space needs `gas_test`, `ventilation` and `attendant`, electrical needs `lockout` and height work needs `barricade`.

## When to use

- Morning permit-to-work review before issuing permits.
- Checking isolations on hot work and confined space permits.
- Finding two crews scheduled to work in the same area at once.

## Usage

```bash
python3 scripts/permit_conflict.py permits.csv
python3 scripts/permit_conflict.py permits.csv --as-of 2026-12-26 --json
python3 scripts/permit_conflict.py permits.csv --json
```

## Output

`permits` lists tags, missing measures and flags; `conflicts` lists overlapping permit pairs with the overlap window; `missing_measures` is a short work list.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Conflict detection is interval comparison on the location string exactly as written; it does not know plant geography, permit validity rules or whether the isolation was physically applied.

## 中文速览

检查同一地点的作业许可时间重叠与高温、受限空间、电气、高处作业缺失的隔离措施。
