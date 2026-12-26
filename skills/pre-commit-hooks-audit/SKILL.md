---
name: pre-commit-hooks-audit
version: 1.0.0
display_name_en: "Pre-commit Hooks Audit"
displayName: "pre-commit 钩子配置审计器"
description: "Pre-commit configuration auditor for developers maintaining repositories. Use when you need to audit a pre-commit hooks config for floating revs like main or HEAD, missing rev fields, repos without hook ids, local hooks without a language, duplicate hook ids and missing baseline hooks. Reads .pre-commit-config.yaml as text offline with the Python standard library and prints findings as text or JSON."
description_en: "Audit pre-commit hook configuration for floating revs, missing fields and duplicate hook ids."
examples_en:
- "Audit our pre-commit hooks config for unpinned revisions"
- "Find local pre-commit hooks missing a language"
- "Pre-commit setup review before enabling it for the team"
triggers:
- pre commit config
- pre-commit hooks
- pin hook revision
- precommit audit
- hook id duplicate
slug: pre-commit-hooks-audit
summary: "审计 .pre-commit-config.yaml：浮动 rev、缺 rev、缺 hook id、local 钩子缺 language、重复 id、缺基线钩子。"
tags: [pre-commit, git, hooks, config, ci]
license: MIT
---

# Pre-commit Hooks Audit

A tolerant line parser walks each repo block, collecting repo URL, rev and hook entries with their language and stages. It flags floating revisions, repos without rev, empty hook lists, local hooks without language, duplicate ids and any of trailing-whitespace, end-of-file-fixer or check-yaml that are not configured.

## When to use

- Before rolling a pre-commit config out to the whole team.
- Auditing a config inherited from another repository.
- CI check that rejects unpinned hook versions.

## Usage

```bash
python3 scripts/precommit_audit.py .pre-commit-config.yaml
python3 scripts/precommit_audit.py config.yaml --json
python3 scripts/precommit_audit.py .pre-commit-config.yaml --json
```

## Output

`summary` counts repos and hooks; `repos` lists each repo with rev and hook ids; `findings` gives rule, severity, target and message.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Line-based parser for the common config layout; exotic YAML features such as anchors, merge keys or multi-line values may be misread silently.

## 中文速览

审计 .pre-commit-config.yaml：浮动 rev、缺 rev、缺 hook id、local 钩子缺 language、重复 id、缺基线钩子。
