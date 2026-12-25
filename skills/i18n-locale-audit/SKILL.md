---
name: i18n-locale-audit
version: 1.0.0
display_name_en: "i18n Locale Audit"
displayName: "多语言文案键审计器"
description: "Audit nested JSON locale files against a base language. Reports missing keys, extra keys, empty translations and placeholder mismatches such as {name}, %(count)s or {{user}} differing between the base and a locale. Flattens nested objects with dot notation, works offline, and prints per-locale counts so translation gaps are obvious before release."
description_en: "Compare JSON locale files for missing, extra, empty and placeholder-mismatched translation keys."
examples_en:
- "Check zh.json for keys missing compared to en.json"
- "Do all our translation files have the same placeholders?"
- "Find empty translations before the release"
triggers:
- i18n audit
- missing translations
- locale keys
- translation check
- placeholder mismatch
slug: i18n-locale-audit
summary: "对比多份 JSON 语言包：缺失键、多余键、空值、占位符不一致，一次列清。"
tags: [i18n, translations, json, qa]
license: MIT
---

# i18n Locale Audit

Flattens nested JSON locale files into dotted keys and compares every locale against a base locale. For each locale you get four kinds of issues: keys present in the base but missing in the locale, keys only present in the locale, keys with empty or whitespace-only values, and placeholder drift where the set of `{name}`, `%(count)s` or `{{user}}` tokens differs from the base string. The base locale is chosen by `--base` or defaults to `en`, `en-US`, `base` or `source`.

## When to use

- A new feature landed and only the English strings were updated.
- You suspect translators dropped `{count}` or renamed `{{user}}` and want a fast check.
- You want a clean non-zero exit code to block a release pipeline on translation gaps.

## Usage

```bash
# audit a directory of locale JSON files
python3 scripts/i18n_audit.py locales/

# choose the base explicitly, return JSON
python3 scripts/i18n_audit.py locales/ --base en.json --json

# or pass individual files
python3 scripts/i18n_audit.py locales/en.json locales/zh-CN.json locales/ja.json
```

## Output

Plain mode prints the base file and key count, then each locale with its issue count and the affected keys. `--json` returns `base`, `base_keys`, `total_issues` and a `locales` object keyed by filename.

## Exit codes

| code | meaning |
|---|---|
| 0 | no issues in any locale |
| 1 | at least one missing, extra, empty or drifted key |
| 2 | no locale files, unreadable file or invalid JSON |

## Limits

JSON only; plural forms, plural categories, ICU message syntax and values that are legitimately identical across languages are not evaluated.

## 中文速览

把多份 JSON 语言包按点号路径拍平后与基准语言比对，报告缺失键、多余键、空译文和占位符不一致（如 `{name}`、`%(count)s`）。只读离线，可直接用于发布前检查。
