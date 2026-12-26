---
name: ugc-rights-release-ledger
version: 1.0.0
display_name_en: "UGC Rights Release Ledger"
displayName: "营销素材授权与到期台账"
description: "UGC marketing asset rights ledger for brand and social media managers. Use when you need to check creator content licences for expiry, missing end dates, unpaid fees and channels used outside the licensed list. Reads a CSV rights register offline with the Python standard library and lists each asset's status and flags as text or JSON."
description_en: "Audit UGC licences for expiry, payment status and unauthorised channel use."
examples_en:
- "Audit our creator content licences for expiring assets"
- "Which UGC videos are used on channels we did not license?"
- "Check for unpaid creator fees before the campaign runs"
triggers:
- ugc rights
- creator licence expiry
- talent release ledger
- content licensing audit
- usage rights
slug: ugc-rights-release-ledger
summary: "核对达人营销素材的授权到期、付款状态和超授权渠道使用。"
tags: [marketing, rights, licensing, creator, csv]
license: MIT
---

# UGC Rights Release Ledger

Tracks each asset's licensed channels, licence start and end, and payment status. It flags assets that are `EXPIRED` or `EXPIRING_SOON`, have no end date, end before they start, are not paid, carry no licensed channel, or were used on channels outside the licensed list. Results are sorted by licence end date so the next renewals appear first.

## When to use

- Quarterly review of influencer content that is still running but out of licence.
- Preparing a list of creators with unpaid fees.
- Checking a media plan against recorded usage rights.

## Usage

```bash
python3 scripts/rights_ledger.py rights.csv
python3 scripts/rights_ledger.py rights.csv --as-of 2026-12-26 --warn-days 30
python3 scripts/rights_ledger.py rights.csv --json
```

## Output

`assets` lists channels, dates, days left, payment status, unauthorised channels and flags; totals summarise flagged assets.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

It records the rights you enter; it does not interpret contract wording, exclusivity clauses or territory terms.

## 中文速览

核对达人营销素材的授权到期、付款状态和超授权渠道使用。
