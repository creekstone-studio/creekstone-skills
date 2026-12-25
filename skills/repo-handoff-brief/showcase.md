# Showcase — Sanitized session handoff brief from a working tree

Captures git state and open markers while redacting emails, IPs and tokens.

```bash
python3 scripts/handoff_brief.py --root .
```

```text
# Session Handoff Brief

## Repository state
- Branch: `master`
- Files scanned: 2
- Uncommitted entries: 1

## Working tree
```
 M src/app.py
```

## Recent commits
- `[33mbf9e27e[m initial`

## Entry documents
- `README.md`

## Open TODO / FIXME
- src/app.py:1: # FIXME: contact [REDACTED_EMAIL]

## Next steps
1. Review the uncommitted entries above and confirm the intended goal.
2. Run the project's test and lint commands before continuing.
3. Verify no credentials or personal identifiers were introduced.
```
