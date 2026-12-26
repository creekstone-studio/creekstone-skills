# Showcase — Short timeline, unowned action item and missing detection section

Checks a postmortem for required sections and action item ownership.

```bash
python3 scripts/postmortem_gap.py postmortem.md
```

```text
sections: 5/7  actions: 2  findings: 5
[M006] MEDIUM no detection or monitoring section
[M008] MEDIUM action item has no owner (- [ ] Update runbook for flag rollback)
[M009] MEDIUM action item has no due date (- [ ] Update runbook for flag rollback)
[M007] LOW    no prevention or lessons section
[M011] LOW    timeline has fewer than 3 entries (2 entries)
```
