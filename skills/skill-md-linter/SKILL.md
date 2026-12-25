---
name: skill-md-linter
version: 1.0.0
display_name_en: "SKILL.md Linter"
displayName: "SKILL.md 规范校验器"
description: "Lint a SKILL.md file before publishing an agent skill. Checks YAML frontmatter, kebab-case naming that matches the folder, description length, SemVer, English word count, usage examples and leftover placeholder markers, then prints a numbered fix list. Works offline on single files or whole folders."
description_en: "Offline SKILL.md linter for frontmatter, naming, SemVer, body length and placeholders."
examples_en:
- "Check whether my SKILL.md is ready to publish"
- "Why does my skill folder fail validation?"
- "Lint every SKILL.md under skills/ and show only failures"
triggers:
- lint skill.md
- validate skill
- skill frontmatter check
- skill quality check
slug: skill-md-linter
summary: "发布前检查 SKILL.md：frontmatter、命名、版本号、正文长度与占位符，一次列出全部待修项。"
tags: [skills, linter, documentation, publishing]
license: MIT
---

# SKILL.md Linter

Check a `SKILL.md` before you ship it: frontmatter fields, folder-matching name, SemVer, description length, body length, usage block and placeholder text. It is a read-only linter — it never edits files, never calls the network and uses only the Python standard library.

## When to use

- You just wrote or edited a `SKILL.md` and want a second pair of eyes before publishing.
- A skill marketplace rejected your upload and you need the exact list of problems.
- You keep many skills in one repository and want a single pass over all of them.

## Usage

```bash
# lint one folder or file
python3 scripts/lint_skill.py path/to/my-skill

# lint every SKILL.md under a tree, machine-readable
python3 scripts/lint_skill.py skills/ --json

# treat warnings as failures for CI
python3 scripts/lint_skill.py skills/ --strict --min-words 120
```

Options: `--json` prints structured findings per file; `--strict` makes warnings fail the run; `--min-words N` sets the body word threshold (default 50).

## Rules

Fatal codes (`F000`-`F008`): missing file, missing frontmatter, missing or malformed kebab-case `name` (2-64 chars), `name` not matching the parent folder, missing or short `description`, non-SemVer `version`, body under the word threshold. Warning codes (`W001`-`W005`): description lacks a when-to-use cue, no H1 title, no fenced code block, leftover `TODO`/`TBD` marker text, fewer than two `examples_en` entries.

## Exit codes

| code | meaning |
|---|---|
| 0 | no fatal findings (warnings allowed unless `--strict`) |
| 1 | at least one fatal finding or a warning under `--strict` |
| 2 | usage error or nothing to lint |

## Limits

It checks structure and conventions only; it does not run the skill, judge writing quality or guess marketplace-specific review rules.

## 中文速览

发布前校验 `SKILL.md`：frontmatter、name 与目录名一致、description 长度、SemVer、正文词数、代码块与占位符。只读、离线、不联网；退出码 0/1/2 可直接接 CI。
