---
name: ui-token-drift-audit
version: 1.0.0
display_name_en: "UI Token Drift Audit"
displayName: "设计 Token 与代码变量漂移核对"
description: "Design token drift auditor for design-system and frontend engineers. Use when you need to compare a design tokens JSON file with CSS custom property declarations and find missing tokens, value mismatches, tokens unused in CSS, extra CSS properties and undefined var() references. Runs offline using the Python standard library and reports drift grouped by code as text or JSON."
description_en: "Compare design tokens JSON with CSS custom properties and report drift."
examples_en:
- "Check design token drift between tokens.json and our CSS"
- "Find CSS variables that no longer match the design tokens"
- "List unused tokens and undefined var references"
triggers:
- design token drift
- css variables audit
- design system lint
- token mismatch
- ui token audit
slug: ui-token-drift-audit
summary: "对比设计 Token JSON 与 CSS 自定义属性，检出缺失、值不一致、未引用和未定义引用。"
tags: [design-system, css, frontend, tokens, audit]
license: MIT
---

# UI Token Drift Audit

Flattens the nested token JSON into dotted paths and maps them to CSS custom property names such as `--color-primary`. Declarations and `var()` references are extracted from the stylesheet, values are normalised for case, whitespace and short hex colours, and differences are reported as `MISSING_IN_CSS`, `VALUE_MISMATCH`, `UNUSED_TOKEN`, `EXTRA_IN_CSS` or `UNDEFINED_REFERENCE`.

## When to use

- Reviewing design-system changes between Figma token export and code.
- Checking a theme stylesheet for leftover or undefined variables.
- Adding a token drift check to a frontend CI job.

## Usage

```bash
python3 scripts/token_drift.py tokens.json styles.css
python3 scripts/token_drift.py tokens.json styles.css --json
python3 scripts/token_drift.py tokens.json app.css
```

## Output

`by_code` counts each drift type; `drifts` lists token name, values where available and a plain detail message.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Compares name and literal value only. It does not resolve CSS variables defined in other files, preprocessors like Sass or Less, or semantic aliases where a token points at another token.

## 中文速览

对比设计 Token JSON 与 CSS 自定义属性，检出缺失、值不一致、未引用和未定义引用。
