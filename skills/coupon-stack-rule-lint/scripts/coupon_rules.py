#!/usr/bin/env python3
"""Lint coupon stacking rules for contradictions, bad values and broken references.

Usage:
  python3 coupon_rules.py rules.json [--as-of YYYY-MM-DD] [--json]
Exit codes: 0 = rules consistent, 1 = at least one finding, 2 = input error.
JSON shape: a list of objects, or {"rules": [...]} where each rule has:
  rule_id, coupon, type ("percent"|"fixed"), value, min_spend (optional),
  max_discount (optional), expires (optional YYYY-MM-DD),
  stackable_with ([coupon, ...]), exclusive_with ([coupon, ...])
"""
import argparse
import datetime as dt
import json
import sys

ERROR_CODES = {
    "CONTRADICTION", "SELF_REFERENCE", "UNKNOWN_COUPON", "INVALID_TYPE", "INVALID_VALUE",
    "PERCENT_OVER_100", "FIXED_ABOVE_MIN_SPEND", "EXPIRED", "MISSING_ID",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json_path")
    ap.add_argument("--as-of", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        as_of = dt.date.fromisoformat(a.as_of) if a.as_of else dt.date.today()
    except ValueError:
        print("error: --as-of must be YYYY-MM-DD", file=sys.stderr)
        return 2
    try:
        with open(a.json_path, encoding="utf-8") as fh:
            raw = json.load(fh)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    rules = raw.get("rules") if isinstance(raw, dict) else raw
    if not isinstance(rules, list) or not rules:
        print("error: rules must be a non-empty list", file=sys.stderr)
        return 2

    findings, coupons, parsed = [], set(), []
    for i, r in enumerate(rules, start=1):
        if not isinstance(r, dict):
            findings.append({"code": "MISSING_ID", "rule": f"#{i}", "detail": "rule is not an object"})
            continue
        rid = str(r.get("rule_id") or "").strip()
        cid = str(r.get("coupon") or "").strip()
        if not rid or not cid:
            findings.append({"code": "MISSING_ID", "rule": rid or f"#{i}", "detail": "rule_id and coupon are required"})
            continue
        if cid in coupons:
            findings.append({"code": "DUPLICATE_COUPON", "rule": rid, "detail": f"coupon {cid} defined more than once"})
        coupons.add(cid)
        typ = str(r.get("type") or "").strip().lower()
        if typ not in ("percent", "fixed"):
            findings.append({"code": "INVALID_TYPE", "rule": rid, "detail": f"type {typ!r} must be percent or fixed"})
        try:
            value = float(r.get("value"))
            min_spend = float(r.get("min_spend") or 0)
        except (TypeError, ValueError):
            findings.append({"code": "INVALID_VALUE", "rule": rid, "detail": "value/min_spend must be numeric"})
            value, min_spend = 0.0, 0.0
        if value <= 0:
            findings.append({"code": "INVALID_VALUE", "rule": rid, "detail": f"value {value} must be > 0"})
        if typ == "percent" and value > 100:
            findings.append({"code": "PERCENT_OVER_100", "rule": rid, "detail": f"percent value {value} > 100"})
        if typ == "fixed" and min_spend > 0 and value > min_spend:
            findings.append({"code": "FIXED_ABOVE_MIN_SPEND", "rule": rid,
                             "detail": f"fixed discount {value} exceeds min_spend {min_spend}"})
        exp = r.get("expires")
        if exp:
            try:
                if dt.date.fromisoformat(str(exp)) < as_of:
                    findings.append({"code": "EXPIRED", "rule": rid, "detail": f"expired on {exp} (as of {as_of})"})
            except ValueError:
                findings.append({"code": "INVALID_EXPIRY", "rule": rid, "detail": f"bad expires date {exp!r}"})
        stack = r.get("stackable_with") or []
        excl = r.get("exclusive_with") or []
        if not isinstance(stack, list) or not isinstance(excl, list):
            findings.append({"code": "INVALID_VALUE", "rule": rid, "detail": "stackable_with/exclusive_with must be lists"})
            stack, excl = [], []
        stack = [str(x) for x in stack]
        excl = [str(x) for x in excl]
        if cid in stack or cid in excl:
            findings.append({"code": "SELF_REFERENCE", "rule": rid, "detail": f"{cid} references itself"})
        for other in sorted(set(stack) & set(excl)):
            findings.append({"code": "CONTRADICTION", "rule": rid, "detail": f"{cid} lists {other} as both stackable and exclusive"})
        parsed.append({"rule_id": rid, "coupon": cid, "type": typ, "value": value, "min_spend": min_spend,
                       "stackable_with": stack, "exclusive_with": excl,
                       "max_discount": r.get("max_discount"), "expires": exp})

    known = {p["coupon"] for p in parsed}
    for p in parsed:
        for ref in p["stackable_with"] + p["exclusive_with"]:
            if ref not in known:
                findings.append({"code": "UNKNOWN_COUPON", "rule": p["rule_id"], "detail": f"references undefined coupon {ref}"})
        for ref in p["stackable_with"]:
            target = next((x for x in parsed if x["coupon"] == ref), None)
            if target and p["coupon"] not in target["stackable_with"] and p["coupon"] not in target["exclusive_with"]:
                findings.append({"code": "ASYMMETRIC_STACK", "rule": p["rule_id"],
                                 "detail": f"{p['coupon']} allows stacking with {ref} but {ref} does not list {p['coupon']}"})

    flagged = bool(findings)
    errors = sum(1 for f in findings if f["code"] in ERROR_CODES)
    result = {"as_of": as_of.isoformat(), "rules": len(parsed), "findings": findings,
              "error_count": errors, "warning_count": len(findings) - errors, "flagged": flagged}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for f in findings:
            print(f"{f['code']} [{f['rule']}] {f['detail']}")
        if not findings:
            print(f"OK: {len(parsed)} coupon rules consistent")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
