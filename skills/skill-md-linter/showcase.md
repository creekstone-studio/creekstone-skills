# Showcase — Lint all ten skills in this repository

Each SKILL.md is checked for frontmatter, folder-matching name, SemVer, description length and body conventions. The repository's own files pass with zero warnings.

```bash
python3 scripts/lint_skill.py ../../skills/  # from this skill folder
```

```text
PASS skills/changelog-semver-writer/SKILL.md (fails=0, warnings=0)
PASS skills/cron-expression-explainer/SKILL.md (fails=0, warnings=0)
PASS skills/csv-key-diff-report/SKILL.md (fails=0, warnings=0)
PASS skills/env-var-audit/SKILL.md (fails=0, warnings=0)
...
PASS skills/sqlite-schema-diff/SKILL.md (fails=0, warnings=0)
```
