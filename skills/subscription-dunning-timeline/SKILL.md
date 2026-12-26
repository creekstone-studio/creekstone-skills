---
name: subscription-dunning-timeline
version: 1.0.0
display_name_en: "Subscription Dunning Timeline"
displayName: "订阅扣款失败催缴时间线生成器"
description: "Subscription dunning timeline builder for billing and customer-success teams. Use when you need to turn failed subscription invoices into a dated retry, grace period, suspension and cancellation timeline and see which stage each invoice has reached. Reads a CSV offline using only the Python standard library and prints stages and next actions as text or JSON."
description_en: "Build retry, grace, suspension and cancellation timelines for failed subscription invoices."
examples_en:
- "Build a dunning timeline for these failed invoices"
- "Which expired subscription invoices have passed the grace period?"
- "Plan retry dates for payment failures"
triggers:
- dunning timeline
- failed payment retry
- subscription grace period
- involuntary churn
- payment retry schedule
slug: subscription-dunning-timeline
summary: "按失败日期生成扣款重试、宽限期结束、停服与取消的时间线。"
tags: [billing, subscription, dunning, payments, csv]
license: MIT
---

# Subscription Dunning Timeline

For each failed invoice the tool places retry events at the configured day offsets, then a grace-end event and a cancellation event. Events already reached by the as-of date are marked `done`, the rest `pending`, and each invoice is assigned a stage from `SCHEDULED` through `RETRYING` and `GRACE_ENDED` to `CANCEL_DUE`.

## When to use

- Reviewing payment failures from yesterday's billing run.
- Deciding which customers should receive a retry or a manual call.
- Auditing whether past-due subscriptions reach suspension on time.

## Usage

```bash
python3 scripts/dunning_timeline.py invoices.csv
python3 scripts/dunning_timeline.py invoices.csv --retry-days 1,3,7 --grace-days 7 --cancel-days 14
python3 scripts/dunning_timeline.py invoices.csv --as-of 2026-12-26 --json
```

## Output

`invoices` contains failed date, stage, next event and the full event list; amounts and customer fields are echoed for downstream notifications.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

It builds the schedule you configure and does not contact any payment provider. Real gateways may skip retries on insufficient-funds or require card-update emails before retrying.

## 中文速览

按失败日期生成扣款重试、宽限期结束、停服与取消的时间线。
