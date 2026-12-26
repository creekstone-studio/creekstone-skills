# Showcase — Duplicate alert name, missing for duration and constant expression

Audits alert rules for missing fields, bad severity and duplicates.

```bash
python3 scripts/alert_rules_audit.py alerts.yaml
```

```text
alerts: 4  findings: 11
[A006] HIGH   HighCpu (line 18): duplicate alert name (first defined on line 4)
[A001] MEDIUM ConstantAlert (line 24): alert has no for duration (fires on a single scrape)
[A002] MEDIUM ConstantAlert (line 24): alert has no severity label
[A007] MEDIUM ConstantAlert (line 24): expr contains no metric identifier (constant expression) (1 > 0)
[A001] MEDIUM HighCpu (line 18): alert has no for duration (fires on a single scrape)
[A001] MEDIUM NoForDuration (line 12): alert has no for duration (fires on a single scrape)
[A004] LOW    ConstantAlert (line 24): alert has neither summary nor description annotation
[A005] LOW    ConstantAlert (line 24): alert has no runbook_url annotation
[A003] LOW    HighCpu (line 18): severity is outside critical/warning/info (page)
[A005] LOW    HighCpu (line 18): alert has no runbook_url annotation
[A005] LOW    NoForDuration (line 12): alert has no runbook_url annotation
```
