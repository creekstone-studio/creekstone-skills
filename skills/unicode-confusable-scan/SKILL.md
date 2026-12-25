---
name: unicode-confusable-scan
version: 1.0.0
display_name_en: "Unicode Confusable Scan"
displayName: "不可见与形近 Unicode 字符扫描器"
description: "Scan source files and text for invisible, bidirectional and visually confusable Unicode characters that can hide malicious code or spoof identifiers. Detects zero-width spaces and joiners, bidi override and isolate controls, Cyrillic and Greek lookalikes of Latin letters, unexpected C0 control characters and leading combining marks. Pure standard library, read-only, with optional strict exit mode."
description_en: "Detect zero-width, bidi-control and confusable Unicode characters in source files."
examples_en:
- "Scan this codebase for zero-width characters and bidi overrides"
- "Check whether an identifier uses Cyrillic lookalikes of Latin letters"
- "Find invisible Unicode in pasted configuration or documentation"
triggers:
- unicode scan
- zero width character check
- homoglyph detect
- bidi override check
slug: unicode-confusable-scan
summary: "检出零宽字符、双向控制符、形近字母与控制字符，防止源码与凭证被伪装。"
tags: [unicode, security, supply-chain, lint]
license: MIT
---

# Unicode Confusable Scan

A read-only, offline scanner for Unicode characters that are easy to hide in code, configuration and identifiers. It uses only `unicodedata` from the Python standard library.

Rules: `U001` invisible characters such as U+200B zero width space, U+200C/200D joiners, U+2060 word joiner and U+FEFF BOM (`HIGH`); `U002` bidirectional controls such as U+202E right-to-left override and U+2066-2069 isolates (`HIGH`); `U003` common Cyrillic, Greek, Ukrainian and Roman-numeral lookalikes of ASCII letters (`MEDIUM`); `U004` C0 control characters other than tab and newline (`MEDIUM`); `U005` combining marks at the start of a line (`LOW`).

By default exit code 1 is returned only when a HIGH severity finding exists; pass `--strict` to fail on any finding. Every hit reports file, line and column so suspicious code can be inspected directly.

## When to use

- Reviewing third-party snippets, configs or dependency files for hidden characters.
- Auditing package names, identifiers and URLs for homoglyph spoofing.
- Adding a supply-chain check to CI for repository source files.

## Usage

```bash
python3 scripts/unicode_scan.py src/
python3 scripts/unicode_scan.py config.toml --strict --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | clean (or only medium/low findings without `--strict`) |
| 1 | high-severity findings, or any finding with `--strict` |
| 2 | path not found or read error |

## Limits

The confusable map covers common Latin lookalikes, not the full Unicode confusable table from UTS #39. Files are decoded as UTF-8 with replacement of invalid bytes; binary files in a scanned directory may produce noise and should be excluded by targeting source directories.

## 中文速览

离线扫描零宽字符、双向控制符（如 RLO）、西里尔/希腊形近字母与异常控制字符，逐条给出文件行列；默认仅高危命中间接失败，`--strict` 可让所有命中返回 1，适用于供应链与代码审查。
