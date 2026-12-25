# Showcase — Release notes since v1.0.0 with a breaking change

Three commits after the tag produce a major bump and a grouped Markdown section.

```bash
python3 scripts/changelog.py --repo <repo>
```

```text
commits: 3 (breaking: 1)
bump: major -> 2.0.0

## [2.0.0] - 2026-12-25

### Breaking

- **feat**: drop legacy auth (7ec3498)

### Fixed

- handle empty rows (542706d)

### Added

- **api**: add export endpoint (cba622e)
```
