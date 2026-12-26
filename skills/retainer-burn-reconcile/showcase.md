# Showcase — Over-burn, duplicate hours and low balance on a retainer register

Reconciles retainer balances against hours logged and marks each matter with flags.

```bash
python3 scripts/retainer_burn.py retainers.csv
```

```text
matters: 3  retainer: 17000.00  net billed: 12300.00  remaining: 4700.00
  Acme / M1: retainer 10000.00, net billed 6000.00, remaining 4000.00
! Beta / M2: retainer 5000.00, net billed 6000.00, remaining -1000.00  [OVER_BURN]
! Gamma / M3: retainer 2000.00, net billed 300.00, remaining 1700.00  [DUPLICATE_HOURS]
```
