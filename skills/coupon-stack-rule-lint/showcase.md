# Showcase — A coupon that is both stackable and exclusive, plus bad values

Lints promotion rule JSON for contradictions, unknown references and invalid values.

```bash
python3 scripts/coupon_rules.py rules.json --as-of 2026-12-26
```

```text
CONTRADICTION [r1] A lists B as both stackable and exclusive
PERCENT_OVER_100 [r2] percent value 150.0 > 100
FIXED_ABOVE_MIN_SPEND [r3] fixed discount 50.0 exceeds min_spend 30.0
ASYMMETRIC_STACK [r1] A allows stacking with B but B does not list A
UNKNOWN_COUPON [r4] references undefined coupon Z
```
