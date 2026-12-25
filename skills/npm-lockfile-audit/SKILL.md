---
name: npm-lockfile-audit
version: 1.0.0
display_name_en: "npm Lockfile Audit"
displayName: "npm 锁文件漂移核查器"
description: "Audit drift between package.json declarations and package-lock.json before you install or deploy. Supports lockfileVersion 1, 2 and 3, resolves top-level declarations across dependencies, devDependencies, optionalDependencies and peerDependencies, checks locked versions against semver ranges and reports missing, mismatched, extraneous and duplicated packages."
description_en: "Compare package.json dependency ranges against package-lock.json and report drift."
examples_en:
- "Is my package-lock.json in sync with package.json?"
- "Which declared dependencies are missing from the lockfile?"
- "Check for duplicate package versions in my npm lockfile"
triggers:
- lockfile audit
- package lock drift
- npm lockfile check
- dependency mismatch
slug: npm-lockfile-audit
summary: "对照 package.json 与 package-lock.json：找出漏锁、版本区间不符、多余锁项与重复版本。"
tags: [npm, javascript, dependencies, lockfile]
license: MIT
---

# npm Lockfile Audit

A read-only consistency check between `package.json` and `package-lock.json` that needs no `npm install` and no network access. It reads declared ranges from `dependencies`, `devDependencies`, `optionalDependencies` and `peerDependencies`, collects locked versions from both the `packages` map (v2/v3) and the legacy `dependencies` tree (v1), and evaluates common semver range forms: exact, `*`, `^`, `~`, `>`, `>=`, `<`, `<=` and `||`.

## When to use

- In CI before `npm ci`, which fails hard when the lockfile is out of sync.
- After manually editing `package.json` or merging a dependency branch.
- When duplicate nested versions of a library are bloating the install or causing subtle bugs.

## Usage

```bash
# audit the current directory
python3 scripts/lockfile_audit.py --root .

# explicit paths and JSON output
python3 scripts/lockfile_audit.py --package app/package.json --lock app/package-lock.json --json
```

## Output

Plain mode prints declared/locked counts, lockfileVersion and grouped issues. `--json` returns `missing_in_lock`, `version_mismatch`, `extraneous_in_lock` and `duplicate_versions`. Duplicate versions are informational and do not by themselves fail the check.

## Exit codes

| code | meaning |
|---|---|
| 0 | every declared package is locked within its declared range |
| 1 | missing, mismatched or extraneous top-level entries |
| 2 | missing or malformed input JSON |

## Limits

The semver evaluator covers the common range operators but not prerelease tag precedence, npm aliases, `file:`/`git:` specs or workspace protocol ranges. It checks consistency, not known vulnerabilities or license terms.

## 中文速览

离线对照 `package.json` 与 `package-lock.json`（v1/v2/v3）：找出声明却未锁、锁定版本不在 semver 区间、锁里多出的顶层包，以及同包多版本重复；`npm ci` 前跑一遍可提前暴露漂移，退出码 1 表示存在不一致。
