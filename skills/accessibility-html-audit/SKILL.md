---
name: accessibility-html-audit
version: 1.0.0
display_name_en: "Accessibility HTML Audit"
displayName: "HTML 无障碍静态审计器"
description: "Accessibility HTML auditor for frontend developers. Use when you need to audit HTML templates for missing lang attributes, images without alt text, form inputs without labels, empty links or buttons, skipped heading levels, duplicate ids and focusable elements inside aria-hidden. Parses HTML offline with the Python standard library and reports line numbers as text or JSON."
description_en: "Static accessibility audit for HTML: alt text, labels, heading order, duplicate ids and aria-hidden."
examples_en:
- "Audit this HTML page for accessibility issues"
- "Check form labels and image alt text before shipping"
- "Accessibility check for our templates directory"
triggers:
- accessibility audit
- html a11y
- img alt missing
- form label check
- aria hidden focusable
slug: accessibility-html-audit
summary: "静态审计 HTML：缺 lang、img 无 alt、表单控件无 label、空链接按钮、标题跳级、重复 id、aria-hidden 内可聚焦元素。"
tags: [accessibility, html, wcag, frontend, audit]
license: MIT
---

# Accessibility HTML Audit

Uses the standard html.parser to track label associations, heading order, id usage and aria-hidden ancestry. Each finding includes the line number and the offending element snippet so fixes are quick to locate.

## When to use

- Before shipping a new page template.
- Auditing server-rendered HTML when no browser is available.
- Triaging a short list of templates after a design change.

## Usage

```bash
python3 scripts/a11y_html_audit.py page.html
python3 scripts/a11y_html_audit.py templates/*.html --json
python3 scripts/a11y_html_audit.py index.html login.html
```

## Output

`files` maps each file to its finding count; `findings` lists rule, severity, file, line, message and detail.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Static checks only: no rendering, no colour contrast calculation, no keyboard or screen-reader testing and no JavaScript-driven content.

## 中文速览

静态审计 HTML：缺 lang、img 无 alt、表单控件无 label、空链接按钮、标题跳级、重复 id、aria-hidden 内可聚焦元素。
