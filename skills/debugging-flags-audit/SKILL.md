---
name: debugging-flags-audit
version: 1.0.0
display_name_en: "Debugging Flags Audit"
displayName: "遗留调试开关检查器"
description: "Debugging flags auditor for release engineers and SREs. Use when you need to audit environment files or config exports for leftover debugging flags such as DEBUG or VERBOSE enabled, log level left at debug, profiler or playground endpoints turned on, wildcard CORS origins and framework debug modes. Reads .env or CSV config offline with the Python standard library and reports findings as text or JSON."
description_en: "Audit env and config files for leftover debugging flags, debug log levels and wildcard CORS."
examples_en:
- "Check this production env file for leftover debugging flags"
- "Are profiler endpoints or wildcard CORS enabled in config?"
- "Pre-release config audit for debug settings"
triggers:
- debug flag audit
- debugging enabled
- verbose mode production
- cors wildcard check
- env config review
slug: debugging-flags-audit
summary: "扫 .env 或配置 CSV 中的调试开关：DEBUG/VERBOSE 为真、日志级别留 debug、profiler 端点、CORS 通配、框架调试标记与疑似泄漏密钥。"
tags: [debugging, configuration, cors, security, env]
license: MIT
---

# Debugging Flags Audit

Accepts a .env style file or a CSV with key,value and optional file columns. Keys are matched against rule families for debug toggles, log levels, developer or profiling endpoints, CORS origins, framework debug flags and high-entropy secret values, each with its own severity.

## When to use

- Before a release, checking the production env template.
- During an incident, confirming debug endpoints are off.
- Reviewing a config export from a staging environment.

## Usage

```bash
python3 scripts/debug_flags_audit.py prod.env
python3 scripts/debug_flags_audit.py config.csv --env staging
python3 scripts/debug_flags_audit.py prod.env --json
```

## Output

`env`, `entries` and `clean` give context; `findings` lists rule, severity, target like file:line KEY, message and evidence value.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Only key/value pairs are inspected; it does not read source code for debugger statements, console logs or hard-coded feature switches.

## 中文速览

扫 .env 或配置 CSV 中的调试开关：DEBUG/VERBOSE 为真、日志级别留 debug、profiler 端点、CORS 通配、框架调试标记与疑似泄漏密钥。
