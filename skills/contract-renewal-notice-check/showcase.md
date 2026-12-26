# Showcase — Auto-renewal notice windows already closed and one due soon

Computes notice deadlines and flags silent-renewal risk, upcoming notices and expired contracts.

```bash
python3 scripts/renewal_notice.py contracts.csv --as-of 2026-12-26
```

```text
as of 2026-12-26 (window 30 days)
! K3 Gamma: ends 2026-12-31, notice deadline 2026-11-01, SILENT_RENEWAL_RISK
! K4 Delta: ends 2026-12-20, notice deadline 2026-12-13, EXPIRED
! K1 Acme: ends 2027-01-15, notice deadline 2026-12-16, SILENT_RENEWAL_RISK
! K5 Eps: ends 2027-02-01, notice deadline 2027-01-02, NOTICE_DUE_SOON
  K2 Beta: ends 2027-03-01, notice deadline 2027-01-30, OK
```
