---
name: markdown-link-check
version: 1.0.0
display_name_en: "Markdown Link Check"
displayName: "Markdown 内链与锚点离线校验器"
description: "Check local Markdown links, image sources, reference definitions and heading anchors offline before publishing docs. Skips external URLs, mailto and data links, resolves relative file paths against each document, and verifies that #fragment anchors match a GitHub-style slug of a heading in the target file. Prints each broken target with its reason."
description_en: "Offline Markdown link checker for local paths, images and heading anchors."
examples_en:
- "Check my docs for broken internal links"
- "Are all heading anchors in this README valid?"
- "Validate image paths and relative links before publishing"
triggers:
- markdown link checker
- broken link check
- check readme links
- validate anchors
slug: markdown-link-audit
summary: "离线检查 Markdown 中的相对路径、图片资源与标题锚点，找出断链和失效跳转。"
tags: [markdown, documentation, links, docs]
license: MIT
---

# Markdown Link Check

An offline link auditor for Markdown trees. It extracts inline links, image sources and reference-style definitions, skips external schemes (`http`, `https`, `mailto`, `tel`, `data`, `javascript`), and checks every local target: the file must exist, and any `#anchor` must match a heading slug generated from the target Markdown file using GitHub-style rules (lowercase, punctuation removed, spaces collapsed to hyphens, Unicode word characters preserved).

## When to use

- Before publishing a README, docs site or release notes.
- After renaming or moving a document inside a docs folder.
- When a repository has many relative links that no CI job currently checks.

## Usage

```bash
# check every Markdown file under a directory
python3 scripts/link_check.py docs/

# check a single file
python3 scripts/link_check.py README.md --json
```

## Output

Plain mode prints files, links and broken counts, then one line per broken target with reason `missing file` or `missing heading anchor`. `--json` returns `files`, `links_checked`, `broken_count`, `broken` and per-file `results`.

## Exit codes

| code | meaning |
|---|---|
| 0 | every local link and anchor resolves |
| 1 | at least one broken local link or anchor |
| 2 | path not found or no Markdown files |

## Limits

External URLs are never fetched, so remote 404s are not detected. Slug generation covers common GitHub heading conventions but not custom heading IDs injected by HTML or markdown extensions, and HTML `<a href>` tags are not parsed.

## 中文速览

离线校验 Markdown 内链、图片、参考式链接与标题锚点：跳过外链，检查相对文件是否存在、`#锚点` 是否命中目标文件的 GitHub 风格标题 slug，逐条报出断链原因；退出码 1 表示存在断链，适合发布前与 CI 使用。
