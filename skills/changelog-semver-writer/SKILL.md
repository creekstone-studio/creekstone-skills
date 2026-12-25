---
name: changelog-semver-writer
version: 1.0.0
display_name_en: "Changelog & SemVer Writer"
displayName: "变更日志与版本号建议器"
description: "Turn git history into a grouped CHANGELOG section and a SemVer bump suggestion. Reads commits since the last tag, parses Conventional Commits types and breaking markers, groups entries into Added, Fixed, Changed and more, then recommends major, minor or patch and the next version. Works offline against any local git repository."
description_en: "Generate a grouped CHANGELOG section and SemVer bump suggestion from local git history."
examples_en:
- "Write the changelog for everything since the last tag"
- "Should the next release be major or minor?"
- "Draft release notes from my conventional commits"
triggers:
- changelog
- release notes
- semver bump
- conventional commits
- next version
slug: changelog-semver-writer
summary: "读 git 提交历史，按 Conventional Commits 生成分组 CHANGELOG 段并建议下一个 SemVer 版本号。"
tags: [git, release, changelog, semver]
license: MIT
---

# Changelog & SemVer Writer

Reads the local git history between two refs, parses Conventional Commits (`feat`, `fix`, `perf`, `refactor`, `docs`, `test`, `build`, `ci`, `chore`, `revert`), and produces a Keep a Changelog style section plus a SemVer recommendation. Breaking changes are detected from `!` after the type or a `BREAKING CHANGE` footer. The bump is major when a breaking change exists, minor when a `feat` exists, patch otherwise; a repository with no tag yet starts at `0.1.0`.

## When to use

- You are about to tag a release and need notes that match the actual commits.
- Your team writes Conventional Commits and you want the next version number derived consistently.
- You want the changelog to live in `CHANGELOG.md` without hand-copying commit subjects.

## Usage

```bash
# preview notes since the last tag
python3 scripts/changelog.py --repo . --json

# compare an explicit range
python3 scripts/changelog.py --from v1.2.0 --to HEAD

# prepend the new section into CHANGELOG.md
python3 scripts/changelog.py --repo . --out CHANGELOG.md
```

The script only runs `git log`, `git describe` and `git rev-list`; it never commits, tags or pushes.

## Output

`--json` returns `current_version`, `bump`, `next_version`, `breaking`, `commits` and the rendered `changelog` text. Plain mode prints the bump line followed by the Markdown section. Non-conventional subjects land in an `Other` group instead of being dropped.

## Exit codes

| code | meaning |
|---|---|
| 0 | section generated |
| 1 | no commits in the requested range |
| 2 | git error or bad arguments |

## Limits

It cannot know whether a commit is semantically breaking if the author did not mark it; the suggestion is a recommendation, not a release decision.

## 中文速览

从本地 git 历史生成 CHANGELOG 分组段落，并按 Conventional Commits 规则建议下一个 SemVer 版本号；支持指定提交区间与写回 `CHANGELOG.md`，只读执行不提交。
