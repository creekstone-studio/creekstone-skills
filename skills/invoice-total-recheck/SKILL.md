---
name: invoice-total-recheck
version: 1.0.0
display_name_en: "Invoice Total Recheck"
displayName: "发票金额重算核对器"
description: "Invoice total rechecker for billing and accounting teams. Use when you need to recompute invoice line items from a CSV export and compare the declared total against quantity times unit price minus discount plus tax, flagging mismatched totals, negative lines, duplicate lines, excessive discounts and odd tax rates. Runs offline with the Python standard library and reports findings as text or JSON."
description_en: "Recompute invoice lines and totals from CSV and flag mismatches, duplicates and excessive discounts."
examples_en:
- "Recheck these invoice totals against line items"
- "Find invoices where the stated total does not add up"
- "Invoice arithmetic audit for a CSV export"
triggers:
- invoice recheck
- invoice total mismatch
- billing arithmetic
- line item recalculation
- invoice audit
slug: invoice-total-recheck
summary: "按行重算数量×单价−折扣再加税，比对发票声明总额，标出总额不符、负数行、重复行、折扣超额、税率异常与缺值。"
tags: [invoice, billing, accounting, csv, finance]
license: MIT
---

# Invoice Total Recheck

Groups CSV rows by invoice, validates numeric fields, recomputes each line as qty times unit price minus discount plus tax and sums to an expected total. It compares that with the declared stated total, checks duplicate lines and discount limits, and looks for tax rate outliers within and across lines.

## When to use

- Checking an exported invoice ledger before payment.
- Spotting vendor invoices whose totals do not add up.
- As a periodic accounts-payable sampling check.

## Usage

```bash
python3 scripts/invoice_recheck.py invoices.csv
python3 scripts/invoice_recheck.py invoices.csv --json
python3 scripts/invoice_recheck.py export/invoices.csv --json
```

## Output

`summary` holds invoice and row counts; `findings` lists rule I001 to I008, severity, target invoice/line and detail with amounts.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Assumes one tax rate per line and that discounts are pre-tax amounts; it does not interpret tax law or rounding policies beyond two decimals.

## 中文速览

按行重算数量×单价−折扣再加税，比对发票声明总额，标出总额不符、负数行、重复行、折扣超额、税率异常与缺值。
