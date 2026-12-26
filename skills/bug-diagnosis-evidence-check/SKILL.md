---
name: bug-diagnosis-evidence-check
version: 1.0.0
display_name_en: "Bug Diagnosis Evidence Check"
displayName: "Bug 诊断证据核对单"
description: "Bug report evidence checker for support, QA and engineering triage. Use when you are diagnosing bugs and need to check each report for reproduction flag, steps, expected and actual behaviour, environment, version, logs and severity before investigation. Reads a JSON list of bug reports offline with the Python standard library and reports missing fields with an evidence score."
description_en: "Score bug reports for diagnostic evidence: repro steps, environment, logs and severity before diagnosing."
examples_en:
- "Check if this bug report has enough evidence for diagnosing bugs"
- "Which tickets are missing reproduction steps or logs?"
- "Diagnosis readiness check for our issue export"
triggers:
- bug diagnosis
- diagnosing bugs
- repro steps missing
- bug report template
- triage readiness
slug: bug-diagnosis-evidence-check
summary: "在开始排查前检查 bug 报告是否带齐复现标记、步骤、期望/实际、环境、版本、日志与严重级别，并给出证据分。"
tags: [bug-triage, debugging, evidence, issue-template, json]
license: MIT
---

# Bug Diagnosis Evidence Check

Each bug is checked against eight evidence fields and gets a score from 0 to 100. Reports under the threshold are marked needs-info with the exact missing fields, and a bug flagged as not reproducible raises a separate high-severity note.

## When to use

- Triaging an incoming bug queue before assigning engineers.
- During support handoff to see which reports need follow-up questions.
- Coaching a team on what a complete bug report contains.

## Usage

```bash
python3 scripts/diagnosis_evidence.py bugs.json
python3 scripts/diagnosis_evidence.py bugs.json --json
python3 scripts/diagnosis_evidence.py bugs.json --min-score 70
```

## Output

`bugs` holds id, readiness, `evidence_score`, `missing` fields and `notes`; `summary` counts total, ready and needs-info reports.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

It checks structural completeness of the report only, not whether the steps actually reproduce the bug or whether the severity is fair.

## 中文速览

在开始排查前检查 bug 报告是否带齐复现标记、步骤、期望/实际、环境、版本、日志与严重级别，并给出证据分。
