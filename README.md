# Creekstone Skills

Twenty small, offline, zero-dependency agent skills for everyday repository work: linting SKILL.md files, Dockerfiles, SQL and Markdown; release notes and SemVer; secret, env var, i18n, license and gitignore audits; OpenAPI, CSV, npm lockfile, JSON Schema and SQLite diffs; flaky test detection, cron explanations, log clustering, regex explanation and Python import-cycle detection.

Every skill ships a Python 3 standard-library script, a `SKILL.md` with usage and exit codes, and a `showcase.md` with a real run. No network calls, no third-party packages, read-only by default.

## Install

```bash
npx skills add creekstone-studio/creekstone-skills
```

Or copy any folder under `skills/` into your agent's skills directory.

## Skills

### Batch 1 — Repo QA, release and ops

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

### Batch 2 — Security, supply chain and static analysis

| Skill | What it does | Exit code 1 when |
|---|---|---|
| [gitignore-checker](skills/gitignore-checker/SKILL.md) | Audit `.gitignore` coverage for secrets and test path ignore status | coverage gap or tracked path |
| [dockerfile-lint](skills/dockerfile-lint/SKILL.md) | Floating tags, root user, unsafe installs, secret ENV and layer hygiene | any error (`--strict` for warnings) |
| [npm-lockfile-audit](skills/npm-lockfile-audit/SKILL.md) | `package.json` vs `package-lock.json` drift and semver range check | missing, mismatched or extraneous entry |
| [license-compliance-scan](skills/license-compliance-scan/SKILL.md) | Node/Python dependency licenses vs allow/deny policy | denied or unknown license |
| [json-schema-validate](skills/json-schema-validate/SKILL.md) | Draft-07 subset JSON Schema validation with JSON-path errors | any validation error |
| [log-error-cluster](skills/log-error-cluster/SKILL.md) | Normalize and cluster log lines, rank recurring error templates | any error-level cluster |
| [regex-explainer](skills/regex-explainer/SKILL.md) | Token-by-token regex explanation, sample tests and ReDoS hints | sample expectation mismatch |
| [sql-antipattern-lint](skills/sql-antipattern-lint/SKILL.md) | `SELECT *`, missing `WHERE`, `= NULL`, injection-prone SQL checks | any error (`--strict` for warnings) |
| [import-cycle-finder](skills/import-cycle-finder/SKILL.md) | Python AST import graph + Tarjan SCC cycle detection | any circular import |
| [markdown-link-check](skills/markdown-link-check/SKILL.md) | Offline relative links, images and heading-anchor validation | any broken local link |

## Conventions

- Python 3.8+ standard library only.
- `--json` on every script for machine-readable output.
- Exit `0` clean, `1` findings, `2` usage or input error.
- `showcase.md` shows one real command and its output.

## License

MIT
