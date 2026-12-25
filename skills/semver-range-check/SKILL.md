---
name: semver-range-check
version: 1.0.0
display_name_en: "SemVer Range Check"
displayName: "SemVer 版本区间判定器"
description: "Check whether a SemVer version satisfies an npm-style range and pick the highest matching version from a candidate list. Supports exact versions, wildcards, caret, tilde, comparison operators, space-separated AND and || OR, plus prerelease opt-in rules. Useful for verifying release gates and dependency constraints without installing a package manager."
description_en: "Evaluate SemVer versions against npm-style ranges and select the highest matching candidate."
examples_en:
- "Does 1.5.0 satisfy ^1.2.0?"
- "Pick the highest version matching ~2.4 from a list"
- "Check if my release version satisfies the peer dependency range"
triggers:
- semver check
- version range
- does version satisfy
- highest matching version
slug: semver-range-check
summary: "判断版本是否满足 ^/~/>=/<=/|| 等 SemVer 区间，或从候选列表中挑出最高满足版本。"
tags: [semver, versioning, release, dependencies]
license: MIT
---

# SemVer Range Check

A small SemVer range evaluator for release checks and dependency reasoning. It parses `major.minor.patch[-prerelease][+build]` and evaluates ranges built from exact versions, `*`/`x`, `^`, `~`, `>=`, `<=`, `>`, `<`, `=`, whitespace AND and `||` OR. Prerelease versions only match a range when one comparator explicitly names a prerelease with the same `major.minor.patch`, following npm semantics. With `--versions`, it sorts all matches and prints the highest one.

## When to use

- Before tagging a release to confirm the version is allowed by a declared peer dependency.
- When choosing the latest compatible patch or minor version from a list of tags.
- In a shell script that needs a dependency-free version gate.

## Usage

```bash
# test a single version against a range
python3 scripts/semver_check.py 1.5.0 '^1.2.0'

# pick the highest matching candidate
python3 scripts/semver_check.py --versions 1.2.0 1.9.3 2.0.0 --range '^1.2.0' --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | version satisfies the range, or at least one candidate matches |
| 1 | no match |
| 2 | malformed version or range |

## Limits

This implements the common npm-style range subset, not every edge case of the full `node-semver` grammar (hyphen ranges like `1.2 - 2.0`, `x` in middle positions and build metadata comparison). For exact spec compliance use a dedicated SemVer library.

## 中文速览

离线判定 SemVer 版本是否满足 `^`、`~`、`>=`、`<=`、`>`、`<`、`=`、`*`、`||` 组合区间，遵守预发布版本不自动命中的 npm 规则；`--versions` 可从候选列表中挑出最高满足版本，满足返回 0，不满足返回 1。
