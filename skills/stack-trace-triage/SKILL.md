---
name: stack-trace-triage
version: 1.0.0
display_name_en: "Stack Trace Triage"
displayName: "异常堆栈聚类与首因定位"
description: "Stack trace triage and log clustering for Python, JavaScript and Java errors. Use when diagnosing bugs from a long log file or CI failure output, when you need to group repeated exceptions by root frame, or when preparing a debugging checklist. Parses traceback frames, separates library frames from application frames, clusters by exception type and top application frame, redacts emails and tokens, and emits verifiable hypotheses. Offline, read-only and standard library only."
description_en: "Offline stack trace triage that clusters exceptions by top application frame."
examples_en:
- "Cluster repeated exceptions in this CI log and find the root frame"
- "Triage a Python traceback and suggest debugging hypotheses"
- "Extract top application frames from a stack trace dump"
triggers:
- diagnosing bugs
- stack trace
- traceback
- log clustering
- root cause
slug: stack-trace-triage
summary: "聚类 Python/JS/Java 异常堆栈，提取应用首因帧与假设。"
tags: [debugging, logs, triage, python]
license: MIT
---

# Stack Trace Triage

A log-first companion to systematic debugging. It turns a wall of tracebacks into a short list of exception clusters, each associated with the first application frame that raised it, so you can decide where to start investigating.

## Supported formats

- Python: `File "path", line N, in func`
- JavaScript / Node: `at func (file:line:col)`
- Java: `at pkg.Class.method(File.java:N)`

A frame is considered library/runtime code if its path contains `site-packages`, `node_modules`, `venv`, `/usr/`, `lib/python`, `jdk/`, or `<frozen`. Clustering uses `(exception type, first application frame)` so the same error raised from two call sites stays distinguishable.

| code | severity | meaning |
|---|---|---|
| `S001` | HIGH | At least one exception stack trace detected |
| `S002` | MEDIUM | Three or more exceptions across the log |
| `S003` | LOW | Fewer than 20% of frames are application code |

Emails and common token prefixes are redacted from error messages before output.

## When to use

- Triaging a failing CI job or production log excerpt.
- Grouping many similar tracebacks before opening bug issues.
- Generating a short list of concrete reproduction hypotheses.

## Usage

```bash
python3 scripts/trace_triage.py app.log
python3 scripts/trace_triage.py app.log --json --max-clusters 5
tail -n 500 ci.log | python3 scripts/trace_triage.py --stdin --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no exception stack traces found |
| 1 | at least one stack trace or finding |
| 2 | missing file or empty input |

## Limits

Go panics and native C++ stack formats are not parsed; only the three formats listed above are recognized. Hypotheses are prompts for investigation, not automatic root-cause conclusions.

## 中文速览

离线异常堆栈分诊器：解析 Python / JavaScript / Java 堆栈，过滤标准库与第三方帧，按「异常类型 + 首个应用帧」聚类，脱敏错误信息并给出可验证调试假设；支持文件、`--stdin` 与 `--json`，退出码 1 表示检出异常。
