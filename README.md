# Creekstone Skills

One hundred small, offline, zero-dependency agent skills for everyday repository work: linting SKILL.md files, Dockerfiles, SQL, Markdown, GitHub Actions, shell scripts and Kubernetes manifests; release notes, SemVer and Python API-surface diffs; secret, env var, i18n, license, gitignore, permission, port, TOML, TLS certificate, HTTP header and Unicode confusable audits; OpenAPI, CSV, JSON, npm lockfile, JSON Schema, SQLite, Compose and CIDR checks; coverage gaps, dead code, flaky tests, cron explanations, log clustering, regex explanation, JWT inspection, HTTP status guidance and Python import-cycle detection; JSONPath extraction, CSV/JSON conversion, YAML validation, ISO-8601 date arithmetic, URL query auditing, offline password entropy, commit message linting, Markdown TOC checks, CSV duplicate detection and strict Base64/Hex codec validation; plus deterministic companions for high-demand AI coding workflows — code review diff risk, session handoff, architecture layer mapping, TDD test scaffolds, issue triage, stack trace triage, near-duplicate functions, pre-commit coverage, trust boundary inventory and static HTML accessibility audits.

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

### Batch 3 — CI, deployment and developer diagnostics

| Skill | What it does | Exit code 1 when |
|---|---|---|
| [docker-compose-check](skills/docker-compose-check/SKILL.md) | Compose dependency cycles, host port collisions, undeclared volumes and secrets | any error (`--strict` for warnings) |
| [github-actions-lint](skills/github-actions-lint/SKILL.md) | Unpinned actions, `write-all`, secret echoes and missing timeouts | any error (`--strict` for warnings) |
| [http-status-explainer](skills/http-status-explainer/SKILL.md) | 60+ HTTP status codes with retry, cache and troubleshooting guidance | unassigned/unknown code |
| [jwt-decoder](skills/jwt-decoder/SKILL.md) | Offline JWT decode (no signature verification), `alg:none`, expiry and claim risks | any error-level finding |
| [semver-range-check](skills/semver-range-check/SKILL.md) | npm-style SemVer range evaluation and highest matching candidate | no version satisfies range |
| [config-json-diff](skills/config-json-diff/SKILL.md) | Path-level JSON diff including type changes and `--ignore` prefixes | any added, removed or changed path |
| [dead-code-finder](skills/dead-code-finder/SKILL.md) | AST-based unreferenced top-level functions, classes and variables | any unused candidate |
| [coverage-gap-report](skills/coverage-gap-report/SKILL.md) | Cobertura XML ranked by risk with compacted uncovered line ranges | any file below `--min-coverage` |
| [file-permission-audit](skills/file-permission-audit/SKILL.md) | World-writable files, exposed secrets, setuid bits and missing shebangs | any error (`--strict` for warnings) |
| [port-conflict-finder](skills/port-conflict-finder/SKILL.md) | Static port inventory across compose, `.env`, Dockerfile and server configs | duplicate port declaration |

### Batch 4 — Shell, crypto, network and config safety

| Skill | What it does | Exit code 1 when |
|---|---|---|
| [bash-strict-check](skills/bash-strict-check/SKILL.md) | Strict mode, unquoted variables, `eval`, `rm -rf` and `curl \| sh` checks | any finding |
| [tls-cert-inspect](skills/tls-cert-inspect/SKILL.md) | Offline PEM X.509 expiry, SAN, weak signature and short RSA key audit | any finding |
| [http-header-audit](skills/http-header-audit/SKILL.md) | Nginx/Apache/Express/HTML security headers and weak CSP/HSTS values | any finding |
| [ip-cidr-calc](skills/ip-cidr-calc/SKILL.md) | CIDR containment, pairwise overlaps, subnet splitting and route summarizing | containment or overlap findings |
| [csv-schema-profile](skills/csv-schema-profile/SKILL.md) | Column type inference, null/unique rates, duplicate headers and mixed types | any quality finding |
| [html-meta-audit](skills/html-meta-audit/SKILL.md) | HTML `lang`, title, description, viewport, OG, `img alt` and duplicate ids | any finding |
| [unicode-confusable-scan](skills/unicode-confusable-scan/SKILL.md) | Zero-width chars, bidi overrides, homoglyphs and control characters | high-severity finding (or any with `--strict`) |
| [toml-config-check](skills/toml-config-check/SKILL.md) | TOML syntax, duplicate keys, debug flags, disabled TLS and plain secrets | any finding |
| [k8s-manifest-check](skills/k8s-manifest-check/SKILL.md) | Privileged, hostNetwork, floating tags, missing limits, hostPath and Secrets | any finding |
| [python-api-surface](skills/python-api-surface/SKILL.md) | AST snapshot and breaking-change diff of public Python API signatures | any HIGH/MEDIUM breaking change |

### Batch 5 — Data, encoding and everyday workflows

| Skill | What it does | Exit code 1 when |
|---|---|---|
| [json-path-extract](skills/json-path-extract/SKILL.md) | JSONPath subset: keys, indexes, wildcards, recursive descent and filters | no match (`2` for syntax or input error) |
| [csv-json-convert](skills/csv-json-convert/SKILL.md) | CSV to JSON/NDJSON with type inference, BOM handling and row-width checks | any conversion finding |
| [yaml-config-check](skills/yaml-config-check/SKILL.md) | Stdlib-only YAML indentation, duplicate keys and risky settings | any finding (`2` for unclosed quote) |
| [iso-date-calc](skills/iso-date-calc/SKILL.md) | ISO-8601 differences, calendar shifts and fixed-offset conversion | informational timezone finding |
| [url-query-inspect](skills/url-query-inspect/SKILL.md) | URL decomposition, duplicate/tracking/sensitive parameter audit with redaction | any finding |
| [password-entropy-audit](skills/password-entropy-audit/SKILL.md) | Offline entropy, weak-password, keyboard-pattern and personal-hint audit | grade is not `strong` |
| [commit-message-lint](skills/commit-message-lint/SKILL.md) | Conventional Commits validation for files, stdin or `git log` | any HIGH finding |
| [markdown-toc-check](skills/markdown-toc-check/SKILL.md) | Heading hierarchy, duplicate anchors and TOC block sync checks | any finding |
| [csv-duplicate-check](skills/csv-duplicate-check/SKILL.md) | Exact duplicate rows, primary-key collisions and blank key detection | any finding |
| [base64-codec-check](skills/base64-codec-check/SKILL.md) | Strict Base64, URL-safe and Hex codec with canonical and UTF-8 checks | any finding |

### Batch 6 — High-demand workflow companions

| Skill | What it does | Exit code 1 when |
|---|---|---|
| [diff-review-risk-audit](skills/diff-review-risk-audit/SKILL.md) | Deterministic code review risk level and merge checklist for a unified diff | any HIGH/MEDIUM finding |
| [repo-handoff-brief](skills/repo-handoff-brief/SKILL.md) | Sanitized session handoff brief from git state and open markers | uncommitted work or open markers |
| [dependency-layer-map](skills/dependency-layer-map/SKILL.md) | Architecture layer map, entrypoints, hubs and reverse layer violations | any reverse layer dependency |
| [tdd-test-scaffold](skills/tdd-test-scaffold/SKILL.md) | Pytest test-case skeleton and boundary plan from Python AST | any high-complexity callable |
| [issue-triage-router](skills/issue-triage-router/SKILL.md) | Rule-based issue category, P0-P3 priority, labels and PII redaction | P0/P1 or missing details |
| [stack-trace-triage](skills/stack-trace-triage/SKILL.md) | Cluster Python/JS/Java exceptions by top application frame | any exception stack trace |
| [near-duplicate-code-scan](skills/near-duplicate-code-scan/SKILL.md) | AST fingerprint scan for renamed near-duplicate functions | any duplicate pair |
| [precommit-coverage-audit](skills/precommit-coverage-audit/SKILL.md) | Pre-commit hook coverage across lint, format, secret, test and typecheck | coverage < 100% |
| [trust-boundary-audit](skills/trust-boundary-audit/SKILL.md) | Static security audit inventory of entrypoints, sources and sinks | any sink or permissive config |
| [a11y-static-audit](skills/a11y-static-audit/SKILL.md) | Static HTML accessibility checklist and score with line numbers | any accessibility finding |

### Batch 7 — Professional services, industrial ops, consumer and platform reviews

Twenty reviewed topics from four domains: law-firm retainer and contract renewal checks, cross-border tax days and interview scorecards, payroll overtime, shift coverage, calibration, permit conflicts, BOM revisions and HACCP logs, coupon stacking, dunning timelines, loyalty points, Schengen stays and UGC rights, plus Terraform plans, feature flag debt, SQL migrations, DNS zones and UI token drift.

| Skill | What it does | Exit code 1 when |
|---|---|---|
| [retainer-burn-reconcile](skills/retainer-burn-reconcile/SKILL.md) | Retainer balances vs logged hours with over-burn, duplicate and low-balance flags | any flag |
| [tax-residency-days-check](skills/tax-residency-days-check/SKILL.md) | Days present per person, country and year against a 183-day threshold | anyone at or above threshold |
| [interview-scorecard-audit](skills/interview-scorecard-audit/SKILL.md) | Missing rounds, blank required items and wide score spread per candidate | any gap or disagreement |
| [contract-renewal-notice-check](skills/contract-renewal-notice-check/SKILL.md) | Notice deadlines, silent-renewal risk and expiring contracts | anything due or missed |
| [payroll-overtime-rule-check](skills/payroll-overtime-rule-check/SKILL.md) | Overtime multipliers, weekly limits and suspicious timesheet rows | overtime or bad rows |
| [shift-coverage-gap-map](skills/shift-coverage-gap-map/SKILL.md) | Headcount gap per shift plus rest-period violations when staff are listed | any gap or rest violation |
| [calibration-due-audit](skills/calibration-due-audit/SKILL.md) | Calibration due dates, overdue and missing-date instruments | overdue, due soon or missing data |
| [loto-permit-conflict-check](skills/loto-permit-conflict-check/SKILL.md) | Overlapping permits per location and missing isolation measures | any conflict or missing tag |
| [bom-revision-impact](skills/bom-revision-impact/SKILL.md) | BOM revision diff with where-used parents for every changed component | any BOM difference |
| [haccp-ccp-log-gap](skills/haccp-ccp-log-gap/SKILL.md) | CCP out-of-limit readings and missing monitoring intervals | any violation or gap |
| [coupon-stack-rule-lint](skills/coupon-stack-rule-lint/SKILL.md) | Coupon stacking contradictions, bad values, unknown refs and expiry | any finding |
| [subscription-dunning-timeline](skills/subscription-dunning-timeline/SKILL.md) | Retry, grace, suspension and cancellation dates for failed invoices | any invoice in dunning |
| [loyalty-points-expiry-audit](skills/loyalty-points-expiry-audit/SKILL.md) | FIFO redemption, expired lots, expiring points and outstanding liability | expired or expiring points |
| [schengen-stay-calculator](skills/schengen-stay-calculator/SKILL.md) | 90-days-in-180-days rolling window check with overstay excess | any overstay |
| [ugc-rights-release-ledger](skills/ugc-rights-release-ledger/SKILL.md) | Creator licence expiry, unpaid fees and unlicensed channel use | any flag |
| [terraform-plan-risk-digest](skills/terraform-plan-risk-digest/SKILL.md) | Terraform plan JSON scored for destroy, replace, IAM and exposure risks | any risk finding |
| [feature-flag-debt-audit](skills/feature-flag-debt-audit/SKILL.md) | Feature flag debt score from age, staleness, ownership and zero usage | any flagged flag |
| [sql-migration-lock-check](skills/sql-migration-lock-check/SKILL.md) | Static scan for lock-heavy and destructive statements in a migration file | any finding |
| [dns-zone-migration-diff](skills/dns-zone-migration-diff/SKILL.md) | BIND zone diff with SOA, NS, CNAME and TTL issues | any difference or issue |
| [ui-token-drift-audit](skills/ui-token-drift-audit/SKILL.md) | Design tokens JSON vs CSS custom properties: missing, mismatched, unused, undefined | any drift |

### Batch 8 — Dynamically probed developer workflow checks

Twenty topics selected from live skills.sh search demand and supply gaps (code review, diagnosing bugs, kubernetes, architecture, pre-commit, debugging, email, pull request, documentation, refactor, accessibility, monitoring, unit test, resume, onboarding, invoice, prompt templates, graphql, postmortem, cache headers). Each was checked for overlap against the previous 80 skills before landing.

| Skill | What it does | Exit code 1 when |
|---|---|---|
| [code-review-patch-scan](skills/code-review-patch-scan/SKILL.md) | Patch hygiene scan for code review: debug residue, secrets, conflict markers, missing tests and lock drift | any finding |
| [bug-diagnosis-evidence-check](skills/bug-diagnosis-evidence-check/SKILL.md) | Bug report evidence score: reproduction steps, environment, version, logs and severity | any missing field or note |
| [kubernetes-manifest-audit](skills/kubernetes-manifest-audit/SKILL.md) | Kubernetes YAML audit: latest tags, privilege, hostPath, resource limits, probes and bare Pods | any finding |
| [architecture-layer-rules](skills/architecture-layer-rules/SKILL.md) | Import edges vs declared layers: upward dependencies, layer skips, cycles and fan-out | any violation |
| [pre-commit-hooks-audit](skills/pre-commit-hooks-audit/SKILL.md) | Pre-commit config audit: floating revs, missing hook ids, local hooks without language, duplicates | any finding |
| [debugging-flags-audit](skills/debugging-flags-audit/SKILL.md) | Env and config scan for debug toggles, debug log level, profiler endpoints and wildcard CORS | any finding |
| [email-dns-auth-check](skills/email-dns-auth-check/SKILL.md) | SPF, DKIM, DMARC and MX checks per domain from a DNS record export | any finding |
| [pull-request-template-audit](skills/pull-request-template-audit/SKILL.md) | PR description audit: issue link, unchecked boxes, test evidence, draft markers and rollback | any finding |
| [docs-command-drift-check](skills/docs-command-drift-check/SKILL.md) | Documented commands and paths that no longer exist; scripts no doc mentions | any finding |
| [refactor-candidate-report](skills/refactor-candidate-report/SKILL.md) | Refactor score per file from size, longest function, parameters, branches and TODOs | score reaches threshold |
| [accessibility-html-audit](skills/accessibility-html-audit/SKILL.md) | Static HTML accessibility: alt text, labels, heading order, duplicate ids and aria-hidden | any finding |
| [monitoring-alert-rule-audit](skills/monitoring-alert-rule-audit/SKILL.md) | Alert rule audit: for duration, severity, runbook, duplicate names and constant expressions | any finding |
| [unit-test-quality-audit](skills/unit-test-quality-audit/SKILL.md) | Test audit: no assertion, assert True only, sleep, unexplained skip and empty body | any finding |
| [resume-keyword-gap-report](skills/resume-keyword-gap-report/SKILL.md) | Resume vs job description keyword match, missing terms, years and contact gaps | any finding |
| [codebase-onboarding-map](skills/codebase-onboarding-map/SKILL.md) | Reading map for an unfamiliar repo: docs, config, entry points, core modules and tests | any finding |
| [invoice-total-recheck](skills/invoice-total-recheck/SKILL.md) | Invoice line recalculation vs stated total, duplicate lines, discounts and tax rates | any finding |
| [prompt-template-variable-check](skills/prompt-template-variable-check/SKILL.md) | Prompt placeholder lint: undefined, unused, malformed, mixed syntax and token budget | any finding |
| [graphql-schema-breaking-diff](skills/graphql-schema-breaking-diff/SKILL.md) | GraphQL SDL diff: removed fields, enum values, union members, type changes, required args | any breaking change |
| [postmortem-gap-check](skills/postmortem-gap-check/SKILL.md) | Postmortem sections, action item owners and due dates, timeline entry count | any finding |
| [cache-header-audit](skills/cache-header-audit/SKILL.md) | Cache-Control conflicts, cacheable sensitive paths, static TTL, validators and immutable | any finding |

## Conventions

- Python 3.8+ standard library only.
- `--json` on every script for machine-readable output.
- Exit `0` clean, `1` findings, `2` usage or input error.
- `showcase.md` shows one real command and its output.

## License

MIT
