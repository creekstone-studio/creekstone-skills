---
name: coupon-stack-rule-lint
version: 1.0.0
display_name_en: "Coupon Stack Rule Lint"
displayName: "优惠叠加规则冲突检查器"
description: "Coupon stacking rule linter for e-commerce promotion teams. Use when you need to check promotion rule JSON for coupons listed as both stackable and exclusive, self references, unknown coupon references, asymmetric stacking, invalid percentages and expired rules. Runs offline with the Python standard library and reports findings with codes and counts as text or JSON."
description_en: "Lint coupon stacking rules for contradictions, bad values and broken references."
examples_en:
- "Lint these coupon stacking rules"
- "Find contradictory stack and exclude rules"
- "Check promotion rules before the sale starts"
triggers:
- coupon rule lint
- promotion stack conflict
- coupon exclusivity
- discount rule check
- promo validation
slug: coupon-stack-rule-lint
summary: "检查优惠券叠加规则中的自相矛盾、未知引用、超过 100% 折扣和过期条目。"
tags: [ecommerce, promotions, coupons, lint, json]
license: MIT
---

# Coupon Stack Rule Lint

Validates a JSON list of coupon rules against themselves. It rejects duplicate coupon IDs, percent values above 100, fixed discounts exceeding the minimum spend, expired rules and self-references. A coupon named in both stackable and exclusive lists produces `CONTRADICTION`; a reference to an undefined coupon produces `UNKNOWN_COUPON`; one-sided stacking lists produce `ASYMMETRIC_STACK` warnings.

## When to use

- Reviewing a promotion rule export before a campaign launch.
- Catching contradictions introduced by a rule editor.
- Cleaning up expired coupons that are still active.

## Usage

```bash
python3 scripts/coupon_rules.py rules.json
python3 scripts/coupon_rules.py rules.json --as-of 2026-12-26 --json
python3 scripts/coupon_rules.py rules.json --json
```

## Output

`findings` carries code, rule and detail; `error_count` and `warning_count` split blocking from advisory issues.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

It checks declared rule metadata only. It does not evaluate cart-level price computation, priority between non-exclusive discounts or regional campaign calendars.

## 中文速览

检查优惠券叠加规则中的自相矛盾、未知引用、超过 100% 折扣和过期条目。
