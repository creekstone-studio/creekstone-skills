---
name: a11y-static-audit
version: 1.0.0
display_name_en: "Static HTML Accessibility Audit"
displayName: "HTML 无障碍静态审计"
description: "Accessibility audit for static HTML files using only Python's html.parser. Use when checking a landing page, documentation site or generated HTML for common WCAG issues without a browser or third-party packages. Flags missing image alt text, unlabeled form controls, skipped or duplicate heading levels, empty links and buttons, missing html lang and title, tables without accessible text, and suspicious inline low-contrast colors. Emits a score, findings with line numbers and a remediation checklist in text or JSON."
description_en: "Offline WCAG-oriented static HTML accessibility audit with findings and score."
examples_en:
- "Audit this HTML page for accessibility issues"
- "Check image alt text, form labels and heading order offline"
- "Score generated HTML for WCAG basics before publishing"
triggers:
- accessibility
- a11y
- wcag
- html audit
- alt text check
slug: a11y-static-audit
summary: "离线检查 alt、表单标签、标题层级、按钮与对比度风险。"
tags: [accessibility, a11y, html, wcag]
license: MIT
---

# Static HTML Accessibility Audit

A zero-dependency accessibility first pass for HTML files. It uses `html.parser` to inspect markup structure and reports concrete, line-numbered issues that are cheap to fix before a page ships.

## Rules

| code | severity | meaning |
|---|---|---|
| `A001` | HIGH / LOW | Image missing `alt`, or empty `alt` without a presentation role |
| `A002` | MEDIUM | Input, select or textarea without an associated label or aria-label |
| `A003` | MEDIUM | Missing `h1`, multiple `h1`, or skipped heading level |
| `A004` | MEDIUM | Anchor with no text and no aria-label |
| `A005` | HIGH | Button with no text and no aria-label |
| `A006` | LOW | `<html>` has no `lang` attribute |
| `A007` | LOW | Inline color literal that may have insufficient contrast |
| `A008` | LOW | Table with no accessible text or aria-label |
| `A009` | LOW | Missing non-empty `<title>` |

The score starts at 100 and deducts 4 points for HIGH, 2 for MEDIUM, and 1 for LOW findings, floored at 0.

## When to use

- Before publishing a static site or generated report.
- In CI as a lightweight HTML accessibility gate.
- When reviewing HTML produced by an AI agent or template engine.

## Usage

```bash
python3 scripts/a11y_audit.py page.html
python3 scripts/a11y_audit.py --root ./dist --json
cat page.html | python3 scripts/a11y_audit.py --stdin
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings across all checked files |
| 1 | at least one accessibility finding |
| 2 | missing input, unreadable file or no HTML files under `--root` |

## Limits

Static markup checks cannot measure real rendered contrast, keyboard focus order, screen-reader behavior or ARIA semantics. A score of 100 means no heuristic rule matched, not full WCAG conformance.

## 中文速览

离线 HTML 无障碍静态审计：基于标准库 `html.parser` 检查图片 alt、表单标签、标题层级、空链接/按钮、lang、title、表格与低对比度内联色，输出行号、评分与整改清单；支持单文件、`--root`、`--stdin` 与 `--json`。
