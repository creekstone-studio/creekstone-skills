---
name: markdown-toc-check
version: 1.0.0
display_name_en: "Markdown TOC Check"
displayName: "Markdown 标题层级与目录锚点检查器"
description: "Validate Markdown heading structure and GitHub-compatible table-of-contents anchors offline. Skips fenced code blocks, detects H1 duplication, missing H1, level jumps and duplicate anchors with numeric suffixes, and generates a TOC for a configurable heading level range. Optionally compares the generated TOC against an existing <!-- toc --> block."
description_en: "Markdown heading hierarchy, anchor collision and table-of-contents validator."
examples_en:
- "Check this Markdown file for heading level jumps and duplicate anchors"
- "Generate a GitHub-compatible table of contents for headings H2 and H3"
- "Verify that the existing TOC block matches the document headings"
triggers:
- markdown toc
- heading check
- anchor duplicate
- md lint
slug: markdown-toc-check
summary: "检查标题层级跳跃、重复锚点、围栏代码块，并生成或校验 TOC 区块。"
tags: [markdown, toc, docs, lint]
license: MIT
---

# Markdown TOC Check

A read-only Markdown structural checker written with the Python standard library. It parses ATX headings while ignoring fenced code blocks, computes GitHub-style anchors (lowercase, punctuation removed, spaces to hyphens, numeric suffix on collision), and can diff those anchors against an existing TOC region.

## Rules

| code | severity | meaning |
|---|---|---|
| `T001` | MEDIUM | heading level jumps more than one level (for example H2 to H4) |
| `T002` | MEDIUM | more than one H1 heading |
| `T003` | LOW | document does not start with an H1 heading |
| `T004` | MEDIUM | duplicate heading text produces suffixed anchors |
| `T005` | MEDIUM | heading with no usable anchor characters |
| `T006` | MEDIUM | existing `<!-- toc -->` ... `<!-- /toc -->` block is out of sync |

## When to use

- Keeping generated README tables of contents accurate in CI.
- Auditing documentation imports for broken hierarchy and colliding anchors.
- Printing a candidate TOC before pasting it into a document.

## Usage

```bash
python3 scripts/toc_check.py README.md
python3 scripts/toc_check.py README.md --print-toc --min-level 2 --max-level 3
python3 scripts/toc_check.py README.md --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings |
| 1 | at least one finding |
| 2 | unreadable file |

## Limits

Setext-style headings (`Title` underlined with `===`), HTML `<h2>` tags and custom heading IDs are not recognized; GitHub's Unicode slug rules are approximated by stripping punctuation and collapsing whitespace.

## 中文速览

离线 Markdown 结构与目录锚点检查器：跳过围栏代码块，检出标题层级跳跃、多个/缺失 H1、重复锚点、空锚点与 TOC 区块过期；支持 `--print-toc`、`--min-level/--max-level` 与 `--json`，退出码 1 表示存在结构问题。
