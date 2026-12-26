---
name: loyalty-points-expiry-audit
version: 1.0.0
display_name_en: "Loyalty Points Expiry Audit"
displayName: "会员积分过期与负债核对器"
description: "Loyalty points expiry and liability auditor for CRM and finance teams. Use when you need to age points lots by expiry month, apply member redemptions first-in-first-out, and quantify expired points, points expiring within a warning window and outstanding liability. Runs offline on a CSV export with the Python standard library and returns per-member lots as text or JSON."
description_en: "Audit loyalty points lots for expiry, FIFO redemption and outstanding liability."
examples_en:
- "Audit loyalty points liabilities from this member CSV"
- "How many points expire in the next 30 days?"
- "Apply FIFO redemptions to these points lots"
triggers:
- loyalty points expiry
- points liability audit
- fifo redemption
- expiring rewards
- member points ledger
slug: loyalty-points-expiry-audit
summary: "按批次 FIFO 核销积分，统计已过期、即将过期积分与未到期积分负债。"
tags: [loyalty, crm, finance, expiry, csv]
license: MIT
---

# Loyalty Points Expiry Audit

Groups points lots by member, sorts them by earn date and expires each lot at the configured number of months. Member redemptions are applied FIFO across active lots before aging, after which each lot is `ACTIVE`, `EXPIRING_SOON` or `EXPIRED`. Totals give expired points, soon-to-expire points and outstanding liability so finance can review the breakage assumption.

## When to use

- Month-end review of expired and expiring loyalty points.
- Checking the points liability figure reported to finance.
- Testing FIFO redemption logic on a sample member export.

## Usage

```bash
python3 scripts/points_expiry.py points.csv
python3 scripts/points_expiry.py points.csv --as-of 2026-12-26 --warn-days 30
python3 scripts/points_expiry.py points.csv --json
```

## Output

`members` holds lots with remaining points and state; `expired_points`, `expiring_soon_points` and `outstanding_points` are totals across members.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Assumes one expiry policy per member (taken from the first lot row) and month-based expiry without rounding to period end. It does not model tier multipliers or points-to-currency conversion.

## 中文速览

按批次 FIFO 核销积分，统计已过期、即将过期积分与未到期积分负债。
