# Showcase — Ranked flag debt: stale, ownerless, permanent and healthy flags

Scores flags by age, staleness, ownership and zero usage for cleanup planning.

```bash
python3 scripts/flag_debt.py flags.csv --as-of 2026-12-26
```

```text
! f_old (owner team-a, age 1090d): STALE,ZERO_USAGE,OLD_FLAG
! f_noowner (owner -, age 208d): NO_OWNER
! f_perm (owner team-b, age 359d): PERMANENT_FLAG
  f_ok (owner team-c, age 55d): ok
```
