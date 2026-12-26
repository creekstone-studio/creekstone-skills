# Showcase — Expiring licence used on an unlicensed channel and an unpaid fee

Audits creator content licences for expiry, payment and channel scope.

```bash
python3 scripts/rights_ledger.py rights.csv --as-of 2026-12-26
```

```text
! A2 (Bob): ends 2025-12-31, pay paid [EXPIRED]
! A1 (Ann): ends 2026-12-31, pay paid [EXPIRING_SOON,CHANNEL_NOT_LICENSED]
    unauthorised channels: xiaohongshu
! A3 (Cid): ends 2027-06-01, pay pending [PAYMENT_PENDING]
```
