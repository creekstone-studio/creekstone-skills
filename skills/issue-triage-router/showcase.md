# Showcase — Priority, labels, route and redaction for a security issue

Applies transparent rules to triage reports and redacts contact details before sharing.

```bash
cat issue.txt | python3 scripts/issue_triage.py --stdin
```

```text
Triage: P0 | security | route=security | labels=security, P0, team:security
  [MEDIUM] T001: Missing reproduction steps
  [LOW] T002: Missing environment or version info
  [HIGH] T004: Potential PII or secret redacted from text
Checklist:
  - Escalate to on-call / security owner immediately
  - Confirm the issue is not a duplicate
  - Verify the reported version and environment
  - Assign an owner and target milestone
```
