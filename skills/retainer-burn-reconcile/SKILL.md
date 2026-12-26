---
name: retainer-burn-reconcile
version: 1.0.0
display_name_en: "Retainer Burn Reconciler"
displayName: "律所预付顾问费消耗对账器"
description: "Retainer burn reconciler for law firm billing clerks. Use when you need to reconcile client retainer balances against logged hours and flag over-burn, low balances, duplicate hours and dormant matters. Reads a retainer CSV offline with the Python standard library and emits a per-matter balance table plus a JSON report with exit codes suitable for CI."
description_en: "Reconcile client retainer balances against logged hours and flag over-burn and duplicate billing."
examples_en:
- "Reconcile these client retainers against logged hours"
- "Flag matters that burned through their retainer"
- "Find duplicate hours in our retainer billing CSV"
triggers:
- retainer reconciliation
- prepaid retainer balance
- law firm billing
- trust ledger burn
- duplicate hours
slug: retainer-burn-reconcile
summary: "核对律所预付顾问费余额、超额工时与重复计费，输出补款提醒清单。"
tags: [legal, billing, finance, reconciliation, csv]
license: MIT
---

# Retainer Burn Reconciler

Reads a CSV register of client retainers and hours logged, then computes the net billed amount (hours times rate minus duplicate hours) and the remaining retainer for each matter. Each matter receives flags such as `OVER_BURN`, `LOW_BALANCE`, `DUPLICATE_HOURS`, `NO_ACTIVITY`, `NO_RETAINER`, and a running total of retainer, net billed and remaining balance.

## When to use

- Month-end retainer review before invoices go out to clients.
- Checking whether any client is close to exhausting a prepaid balance.
- Spotting duplicate hours that inflate a bill.

## Usage

```bash
python3 scripts/retainer_burn.py retainers.csv
python3 scripts/retainer_burn.py retainers.csv --json
python3 scripts/retainer_burn.py retainers.csv --low-ratio 0.2 --json
```

## Output

Plain mode prints one line per matter with retainer, net billed, remaining and flags. `--json` adds `matters`, `totals` and `flagged`.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

It does not judge whether an hourly rate is fair or whether work was actually performed; it only reconciles the numbers you give it. Duplicate hours must be supplied in their own column.

## 中文速览

核对律所预付顾问费余额、超额工时与重复计费，输出补款提醒清单。
