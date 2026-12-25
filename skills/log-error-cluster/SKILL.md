---
name: log-error-cluster
version: 1.0.0
display_name_en: "Log Error Cluster"
displayName: "日志错误模板聚类器"
description: "Cluster a log file into normalized templates and rank recurring error lines so you can find the real incident in a noisy log. Masks timestamps, UUIDs, IPs, hex addresses, file paths and numbers before grouping, marks ERROR/FATAL/EXCEPTION lines and reports occurrence counts with first and last line numbers. Works offline on any text log."
description_en: "Normalize and cluster log lines to rank recurring errors with counts and line ranges."
examples_en:
- "Find the most frequent error patterns in this log"
- "Cluster duplicate stack traces and count them"
- "Summarize recurring exceptions in a service log"
triggers:
- log analyzer
- cluster log errors
- find recurring errors
- log pattern
slug: log-error-cluster
summary: "把重复日志归一为模板并聚类排序，找出高频报错与首次/末次出现的行号。"
tags: [logging, debugging, ops, incident]
license: MIT
---

# Log Error Cluster

A read-only log triage tool for large text logs. It replaces variable tokens — UUIDs, ISO timestamps, IPv4 addresses, hex addresses, slash-separated paths and numbers — with placeholders, groups identical normalized templates, flags lines containing `ERROR`, `FATAL`, `CRITICAL`, `EXCEPTION`, `TRACEBACK`, `PANIC` or `SEVERE`, and ranks error clusters by frequency. Each cluster records its count, first and last line number and one raw sample.

## When to use

- When an incident log is thousands of lines and the same error repeats with different IDs.
- Before pasting a log into a ticket or an LLM, to compress it into distinct templates.
- When you want to know whether an error is a single event or a sustained loop.

## Usage

```bash
# cluster a log file, showing templates with >= 2 occurrences
python3 scripts/log_cluster.py app.log

# only error-level clusters, top 10, JSON output
python3 scripts/log_cluster.py app.log --errors-only --top 10 --json

# pipe from stdin
tail -n 2000 app.log | python3 scripts/log_cluster.py -
```

## Options

`--min-count N` sets the minimum occurrences to report (default 2); `--errors-only` hides informational templates; `--top N` limits output (default 20); `--json` returns structured clusters.

## Exit codes

| code | meaning |
|---|---|
| 0 | no reported error-level clusters |
| 1 | at least one reported error-level cluster |
| 2 | unreadable log or invalid arguments |

## Limits

Normalization is regex-based and language-agnostic, not a parser for structured JSON logs or multiline stack traces: a stack trace is split into individual lines. Adjust the `NORMALIZERS` list if your logs contain domain-specific IDs that should be masked too.

## 中文速览

把日志中的时间戳、UUID、IP、路径、数字归一为占位符后聚类，按频次排序高频错误模板，并给出首次/末次行号与原始样例；支持 stdin、`--errors-only` 与 `--json`，命中错误级聚类时退出码 1。
