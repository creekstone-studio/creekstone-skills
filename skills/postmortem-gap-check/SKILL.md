---
name: postmortem-gap-check
version: 1.0.0
display_name_en: "Postmortem Gap Check"
displayName: "事故复盘缺项检查单"
description: "Postmortem gap checker for SRE and engineering managers. Use when you need to audit an incident postmortem for required sections such as impact, timeline, root cause, action items, detection and prevention, and to check whether action items have owners and due dates. Reads a Markdown postmortem offline with the Python standard library and reports gaps as text or JSON."
description_en: "Check postmortems for impact, timeline, root cause, action items with owners and due dates."
examples_en:
- "Check this postmortem for missing sections and unowned action items"
- "Postmortem review before sharing with leadership"
- "Incident review gap check"
triggers:
- postmortem review
- incident postmortem
- action item owner
- incident timeline
- postmortem template
slug: postmortem-gap-check
summary: "检查复盘文档是否有影响、时间线、根因、行动项、检测与预防章节，行动项是否缺负责人或期限，时间线是否少于三条。"
tags: [postmortem, incident, markdown, sre, review]
license: MIT
---

# Postmortem Gap Check

Splits the document by Markdown headings, maps each heading against a list of required section synonyms including Chinese labels, and then examines the action items section for owner markers and due dates. It also counts timeline entries and flags timelines with fewer than three.

## When to use

- Reviewing an incident report before publishing it.
- Standardising postmortem quality across teams.
- A quick check on action items after an incident review meeting.

## Usage

```bash
python3 scripts/postmortem_gap.py postmortem.md
python3 scripts/postmortem_gap.py incidents/2026-12-01.md --json
python3 scripts/postmortem_gap.py postmortem.md --json
```

## Output

`summary` lists sections found and missing, action and timeline counts; `findings` lists rule M001 to M011, severity, message and detail.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Judges structure, not quality; it cannot tell whether a root cause is actually correct or whether the action items are sufficient.

## 中文速览

检查复盘文档是否有影响、时间线、根因、行动项、检测与预防章节，行动项是否缺负责人或期限，时间线是否少于三条。
