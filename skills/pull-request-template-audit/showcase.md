# Showcase — WIP pull request missing issue link, test evidence and rollback note

Audits a PR description against template expectations.

```bash
python3 scripts/pr_template_audit.py pr.md --title "WIP: retry invoice export"
```

```text
description: 208 chars, 3 heading(s), 2 checkbox(es), 5 finding(s)
[P005] HIGH   draft/WIP marker present
[P002] MEDIUM no linked issue or ticket reference
[P003] MEDIUM 1 checklist item(s) left unchecked: Docs updated
[P004] MEDIUM no test evidence section or 'Tests:' line
[P007] LOW    no rollback or risk note
```
