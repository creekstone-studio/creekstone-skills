---
name: interview-scorecard-audit
version: 1.0.0
display_name_en: "Interview Scorecard Audit"
displayName: "面试评分表完整性核单"
description: "Interview scorecard completeness audit for recruiting coordinators and hiring managers. Use when you need to check interview scorecard exports for missing rounds, blank required items, unknown scoring items and wide score disagreement before a hiring decision. Works offline on a CSV export with the Python standard library and prints per-candidate gaps as text or JSON."
description_en: "Audit interview scorecards for missing rounds, blank required items and score disagreement."
examples_en:
- "Audit our interview scorecards before the debrief"
- "Which candidates are missing a scorecard round?"
- "Find scorecard items left blank or scored inconsistently"
triggers:
- interview scorecard audit
- scorecard completeness
- missing interview feedback
- interviewer disagreement
- hiring debrief checklist
slug: interview-scorecard-audit
summary: "查出面试缺轮次、必评项空白、未知评分项与评分分歧过大的候选人。"
tags: [recruiting, hr, interview, audit, csv]
license: MIT
---

# Interview Scorecard Audit

Groups scorecards by candidate, expects rounds 1 through N, and compares the required and scored item lists on each row. It reports missing rounds, blank or unknown items, and the score spread across interviewers, flagging any candidate whose spread exceeds the configured threshold so the debrief can plan a calibration conversation.

## When to use

- Before a hiring debrief, to see which feedback is still missing.
- Checking that every interviewer completed the required competency items.
- Flagging roles where interviewers disagree widely.

## Usage

```bash
python3 scripts/scorecard_audit.py scorecards.csv
python3 scripts/scorecard_audit.py scorecards.csv --rounds 4 --spread 1.5
python3 scripts/scorecard_audit.py scorecards.csv --json
```

## Output

`candidates` lists rounds done, missing rounds, score spread and flags; `rows` lists per-interviewer missing and unknown items.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

It checks structure and numeric spread only. It cannot judge whether a score is justified or whether the scorecard rubric itself is well designed.

## 中文速览

查出面试缺轮次、必评项空白、未知评分项与评分分歧过大的候选人。
