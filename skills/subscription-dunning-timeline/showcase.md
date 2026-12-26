# Showcase — One invoice mid-retry and one past the cancellation date

Projects retry, grace, suspension and cancellation events per failed invoice.

```bash
python3 scripts/dunning_timeline.py invoices.csv --as-of 2026-12-26
```

```text
I2 Cust2 50.00 failed 2026-12-01 [CANCEL_DUE] complete
I1 Cust 100.00 failed 2026-12-24 [RETRYING] next: retry_2 on 2026-12-27
```
