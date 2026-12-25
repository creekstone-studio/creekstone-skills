---
name: html-meta-audit
version: 1.0.0
display_name_en: "HTML Meta Audit"
displayName: "HTML 元数据与可访问性基础审计器"
description: "Audit static HTML pages for metadata, SEO and accessibility basics offline with the standard library HTMLParser. Checks html lang, title presence and length, meta description and viewport, Open Graph tags, heading structure (h1 count), images without alt text, empty or placeholder links, and duplicate id attributes. Useful for release checks on documentation and landing pages."
description_en: "Offline HTML metadata, SEO and accessibility baseline audit for static pages."
examples_en:
- "Audit this HTML page for missing title, description and viewport"
- "Find images without alt attributes and duplicate id values"
- "Check Open Graph tags and heading structure before publishing docs"
triggers:
- html meta audit
- seo html check
- accessibility html lint
- html head check
slug: html-meta-audit
summary: "离线检查 HTML 的 lang、title、description、viewport、OG、img alt 与重复 id。"
tags: [html, seo, accessibility, lint]
license: MIT
---

# HTML Meta Audit

A read-only, offline HTML baseline auditor built on `html.parser` from the Python standard library. It parses one or more HTML files or a directory of `.html`/`.htm` pages and emits structured findings.

Rules: `M001` missing `<html lang>`, `M002` missing or empty `<title>`, `M003` title longer than 70 characters, `M004` missing `<meta name=description>`, `M005` description shorter than 50 characters, `M006` missing viewport meta, `M007` `<img>` without `alt`, `M008` no `<h1>`, `M009` more than one `<h1>`, `M010` empty or `#` links, `M011` duplicate `id` attributes and `M012` missing Open Graph tags (`og:title`, `og:description`, `og:image`, `og:url`).

## When to use

- Before publishing a static site, docs build or landing page.
- Reviewing generated HTML for broken accessibility basics such as missing alt text.
- Enforcing a minimum SEO metadata checklist in CI.

## Usage

```bash
python3 scripts/html_audit.py index.html
python3 scripts/html_audit.py dist/ --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings |
| 1 | at least one finding |
| 2 | path not found or read error |

## Limits

This is a tag-level static check, not a rendered DOM or WCAG conformance audit: JavaScript-generated markup, computed alt relevance and CSS visibility are outside scope. Findings are ranked as hints; some low-severity rules may be intentionally waived for internal pages.

## 中文速览

基于标准库 HTMLParser 的离线审计：检查 `lang`、title 长度、description、viewport、OG 标签、h1 数量、img alt、空链接与重复 id；适合静态站点与文档构建发布前门禁，支持目录扫描与 `--json`。
