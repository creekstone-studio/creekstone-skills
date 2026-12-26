# Showcase — Mismatched totals, duplicate line, negative line and discount over gross

Recomputes invoice lines and compares with the stated total.

```bash
python3 scripts/invoice_recheck.py invoices.csv
```

```text
invoices: 3  rows: 6  findings: 8
[I001] HIGH   INV-1: stated total does not match recomputed total (stated 110.00 vs recomputed 126.50 (diff -16.50))
[I001] HIGH   INV-2: stated total does not match recomputed total (stated 110.00 vs recomputed 220.00 (diff -110.00))
[I001] HIGH   INV-3: stated total does not match recomputed total (stated 0.00 vs recomputed -70.00 (diff +70.00))
[I002] HIGH   INV-3/line 1: non-positive quantity or negative unit price (qty=-1 price=50)
[I004] HIGH   INV-3/line 2: discount exceeds line gross amount (discount 50.00 > gross 40.00)
[I003] MEDIUM INV-2/line 1: duplicate line within the same invoice (duplicate of: setup x1 @ 100)
[I005] LOW    INV-3: tax rate outside 0-30% or differs across lines (tax rate spread across lines: 0.1, 0.5)
[I005] LOW    INV-3/line 2: tax rate outside 0-30% or differs across lines (tax_rate=0.5)
```
