---
name: monitoring-alert-rule-audit
version: 1.0.0
display_name_en: "Monitoring Alert Rule Audit"
displayName: "监控告警规则审计器"
description: "Monitoring alert rule auditor for SRE and platform teams. Use when you need to audit Prometheus style alert rules for missing for durations, missing or invalid severity labels, absent summary or runbook annotations, duplicate alert names and constant expressions. Reads a rules YAML file offline with the Python standard library and reports findings as text or JSON."
description_en: "Audit monitoring alert rules for missing for, severity, runbook and duplicate alert names."
examples_en:
- "Audit our monitoring alert rules before deploying"
- "Find alerts without for duration or runbook"
- "Prometheus alert rule hygiene check"
triggers:
- alert rules audit
- prometheus rules
- monitoring alerts
- missing runbook
- alert severity
slug: monitoring-alert-rule-audit
summary: "审计 Prometheus 风格告警规则：缺 for、缺 severity 或非法值、缺 summary/runbook、重复 alert 名、常量表达式、缺 expr。"
tags: [monitoring, alerting, prometheus, yaml, observability]
license: MIT
---

# Monitoring Alert Rule Audit

Line-parses the rules file into alert entries with expr, for, severity, labels and annotations. Each alert is checked for an expr, a non-constant expression, a for duration, a valid severity, a summary or description and a runbook_url; duplicate alert names across the file are flagged separately.

## When to use

- Before committing new alert rules.
- Reviewing alerts inherited from an old on-call setup.
- A weekly hygiene check on the monitoring repository.

## Usage

```bash
python3 scripts/alert_rules_audit.py alerts.yaml
python3 scripts/alert_rules_audit.py rules/*.yaml --json
python3 scripts/alert_rules_audit.py alerts.yaml --json
```

## Output

`alerts` counts parsed rules; `findings` lists rule A001 to A008, severity, target with line number, message and optional detail.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Reads the common one-field-per-line YAML layout; multi-line expr blocks, templating and PromQL semantics are not evaluated.

## 中文速览

审计 Prometheus 风格告警规则：缺 for、缺 severity 或非法值、缺 summary/runbook、重复 alert 名、常量表达式、缺 expr。
