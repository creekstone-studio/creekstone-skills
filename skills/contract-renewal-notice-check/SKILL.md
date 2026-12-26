---
name: contract-renewal-notice-check
version: 1.0.0
display_name_en: "Contract Renewal Notice Check"
displayName: "合同续约通知期到期台账"
description: "Contract renewal notice deadline tracker for legal ops and contract administrators. Use when you need to compute notice deadlines from contract end dates and notice periods, and flag agreements where a notice window is due soon, already missed or silently renewing. Reads a CSV register offline with the Python standard library and reports status per contract as text or JSON."
description_en: "Track contract renewal notice deadlines and flag missed or upcoming notice windows."
examples_en:
- "Which contracts need a renewal notice this month?"
- "Check our contract register for missed notice deadlines"
- "Flag auto-renewing contracts where the notice window has passed"
triggers:
- contract renewal deadline
- notice period tracker
- auto renewal alert
- contract expiry register
- notice window missed
slug: contract-renewal-notice-check
summary: "按合同结束日与通知天数算通知截止日，标出将错过通知窗口的自动续约合同。"
tags: [legal, contracts, compliance, deadline, csv]
license: MIT
---

# Contract Renewal Notice Check

Computes the notice deadline for every contract as the end date minus the notice days, then classifies it against the as-of date: `EXPIRED`, `SILENT_RENEWAL_RISK` for auto-renewing contracts whose notice window has already closed, `NOTICE_DUE_SOON` inside the window, and `NON_RENEWAL_NOTICE_DUE` for fixed-term agreements that require an active non-renewal notice.

## When to use

- Monthly legal-ops review of upcoming renewal deadlines.
- Catching auto-renewing contracts before a notice window closes.
- Building a short list of counterparties to email this week.

## Usage

```bash
python3 scripts/renewal_notice.py contracts.csv
python3 scripts/renewal_notice.py contracts.csv --as-of 2026-12-26 --window 30
python3 scripts/renewal_notice.py contracts.csv --json
```

## Output

`contracts` is sorted by notice deadline with days remaining, renewal mode and status; `flagged` is true when anything is not OK.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Uses calendar days and the notice_days you provide. It does not parse clauses from contract text, handle jurisdiction-specific holiday rules or send any notifications.

## 中文速览

按合同结束日与通知天数算通知截止日，标出将错过通知窗口的自动续约合同。
