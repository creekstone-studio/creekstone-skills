# Showcase — Floating rev, repo without hooks and duplicate hook id

Audits a pre-commit config for unpinned hooks and incomplete repo blocks.

```bash
python3 scripts/precommit_audit.py precommit.yaml
```

```text
repos: 3  hooks: 4  findings: 4
[P001] HIGH   https://github.com/pre-commit/pre-commit-hooks: floating rev 'main': pin to a tag or commit SHA
[P003] MEDIUM https://github.com/psf/black: repo block declares no hook id
[P004] MEDIUM local:check-yaml: local hook has no language
[P005] LOW    check-yaml: duplicate hook id (first declared in https://github.com/pre-commit/pre-commit-hooks)
```
