# Creekstone Skills

Ten small, offline, zero-dependency agent skills for everyday repository work: linting SKILL.md files, release notes and SemVer, secret scanning, env var audits, i18n locale audits, OpenAPI breaking-change checks, CSV keyed diffs, flaky test detection, cron explanations and SQLite schema diffs.

Every skill ships a Python 3 standard-library script, a `SKILL.md` with usage and exit codes, and a `showcase.md` with a real run. No network calls, no third-party packages, read-only by default.

## Install

```bash
npx skills add creekstone-studio/creekstone-skills
```

Or copy any folder under `skills/` into your agent's skills directory.

## Skills

| Skill | What it does | Exit code 1 when |
|---|---|---|
| [skill-md-linter](skills/skill-md-linter/SKILL.md) | Lint `SKILL.md` frontmatter, naming, SemVer, body length and placeholders | any fatal finding |
| [changelog-semver-writer](skills/changelog-semver-writer/SKILL.md) | Grouped CHANGELOG section + SemVer bump from Conventional Commits | no commits in range |
| [secret-leak-scanner](skills/secret-leak-scanner/SKILL.md) | Regex scan for hard-coded keys, tokens and private keys (redacted output) | any finding |
| [env-var-audit](skills/env-var-audit/SKILL.md) | Compare env vars read in code vs `.env.example` and `.env` | undocumented or missing vars |
| [i18n-locale-audit](skills/i18n-locale-audit/SKILL.md) | Missing, extra, empty and placeholder-mismatched translation keys | any issue |
| [openapi-breaking-diff](skills/openapi-breaking-diff/SKILL.md) | Classify OpenAPI 2/3 JSON changes as breaking vs info | any breaking change |
| [csv-key-diff-report](skills/csv-key-diff-report/SKILL.md) | Keyed CSV diff with added, removed and changed rows | any difference |
| [flaky-test-finder](skills/flaky-test-finder/SKILL.md) | Find tests that both pass and fail across JUnit XML runs | any flaky test |
| [cron-expression-explainer](skills/cron-expression-explainer/SKILL.md) | Explain 5-field cron, compute next runs, flag the OR-semantics trap | invalid crontab line |
| [sqlite-schema-diff](skills/sqlite-schema-diff/SKILL.md) | Table/column/index diff between two SQLite files + migration sketch | any schema difference |

## Conventions

- Python 3.8+ standard library only.
- `--json` on every script for machine-readable output.
- Exit `0` clean, `1` findings, `2` usage or input error.
- `showcase.md` shows one real command and its output.

## License

MIT
