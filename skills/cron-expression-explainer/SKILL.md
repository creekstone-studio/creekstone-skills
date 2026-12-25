---
name: cron-expression-explainer
version: 1.0.0
display_name_en: "Cron Expression Explainer"
displayName: "Cron 表达式解释器"
description: "Explain five-field cron expressions in plain English and compute the next scheduled run times. Supports lists, ranges, steps and month or weekday names, handles the Sunday as 7 alias, and warns when both day-of-month and day-of-week are restricted because cron then fires when either matches. Can also parse a whole crontab-style file and report invalid lines with their line numbers."
description_en: "Explain five-field cron expressions in English, compute next run times and flag OR-semantics traps."
examples_en:
- "What does 0 9 * * 1-5 mean and when does it run next?"
- "Explain every cron job in my crontab file"
- "Why is my cron job running on the wrong days?"
triggers:
- cron explain
- crontab parser
- cron schedule
- next run time
- cron expression
slug: cron-expression-explainer
summary: "把 5 段 cron 表达式翻译成英文说明，算出接下来几次运行时间，并提示 day-of-month 与 day-of-week 同时限定的 OR 语义。"
tags: [cron, scheduler, devops, cli]
license: MIT
---

# Cron Expression Explainer

Translates a standard five-field cron expression (`minute hour day-of-month month day-of-week`) into a short English sentence and computes the next N fire times from a given start moment. It supports `*`, lists, ranges, steps, weekday names `mon` through `sun`, month names `jan` through `dec`, and treats 7 as Sunday. When both the day-of-month and day-of-week fields are restricted, classic cron fires when either matches, so the script calls out that trap explicitly.

## When to use

- You inherited a crontab line and want to confirm what schedule it really encodes.
- You need the next few fire times to check whether a job collides with another window.
- A job runs on days you did not expect and you suspect day-of-month and day-of-week both being set.

## Usage

```bash
# explain one expression and show the next 5 runs
python3 scripts/cron_explain.py "*/15 9-17 * * 1-5"

# compute from a fixed moment
python3 scripts/cron_explain.py "0 2 1 * *" --next 3 --from 2026-01-01T00:00

# explain every line of a crontab-style file
python3 scripts/cron_explain.py --file crontab.txt --json
```

## Output

Plain mode prints the English explanation, a warning about OR semantics when relevant, and the next run timestamps. `--file` prints one block per line and reports invalid lines with their line numbers. `--json` returns `explanation`, parsed `fields`, `day_or_semantics` and `next`.

## Exit codes

| code | meaning |
|---|---|
| 0 | every expression parsed |
| 1 | at least one invalid line in `--file` mode |
| 2 | invalid expression, bad date or missing input |

## Limits

Five-field classic cron only: no `@reboot` style macros, no six- or seven-field Quartz variants and no month-ends like `L`. Next-run calculation is a bounded minute scan in local time and ignores daylight-saving transitions.

## 中文速览

把 5 段 cron 表达式翻成英文说明，算出接下来 N 次运行时间，并提示「日 + 星期同时限定」时按 OR 触发的经典陷阱；也支持逐行解析 crontab 文件并报告错误行号。
