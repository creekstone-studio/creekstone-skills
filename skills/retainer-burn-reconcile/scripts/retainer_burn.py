#!/usr/bin/env python3
"""Reconcile law-firm retainer balances against logged hours.

Usage:
  python3 retainer_burn.py retainers.csv [--json] [--low-ratio 0.15]
Exit codes: 0 = all matters within retainer, 1 = at least one flag, 2 = input error.
CSV columns: client,matter,retainer_amount,hours_logged,hourly_rate,duplicate_hours
(duplicate_hours is optional and defaults to 0).
"""
import argparse
import csv
import json
import sys


def num(v, field, row):
    try:
        return float(str(v).strip())
    except (TypeError, ValueError):
        raise ValueError(f"row {row}: {field} is not numeric: {v!r}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_path")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--low-ratio", type=float, default=0.15)
    a = ap.parse_args()
    try:
        with open(a.csv_path, newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        if not rows:
            raise ValueError("empty CSV")
        if "client" not in rows[0] or "retainer_amount" not in rows[0]:
            raise ValueError("missing required columns client/matter/retainer_amount/hours_logged/hourly_rate")
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    out, flagged = [], False
    totals = {"retainer": 0.0, "billed": 0.0, "remaining": 0.0}
    for i, r in enumerate(rows, start=2):
        try:
            ret = num(r.get("retainer_amount"), "retainer_amount", i)
            hrs = num(r.get("hours_logged"), "hours_logged", i)
            rate = num(r.get("hourly_rate"), "hourly_rate", i)
            dup = num(r.get("duplicate_hours") or 0, "duplicate_hours", i)
            if ret < 0 or hrs < 0 or rate < 0 or dup < 0:
                raise ValueError(f"row {i}: negative value")
        except ValueError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        billed = round(hrs * rate, 2)
        refund = round(dup * rate, 2)
        net = round(billed - refund, 2)
        remaining = round(ret - net, 2)
        flags = []
        if net > ret:
            flags.append("OVER_BURN")
        elif 0 < remaining <= ret * a.low_ratio:
            flags.append("LOW_BALANCE")
        if dup > 0:
            flags.append("DUPLICATE_HOURS")
        if hrs == 0:
            flags.append("NO_ACTIVITY")
        if ret == 0 and billed > 0:
            flags.append("NO_RETAINER")
        if flags:
            flagged = True
        totals["retainer"] += ret
        totals["billed"] += net
        totals["remaining"] += remaining
        out.append({
            "client": r.get("client", ""), "matter": r.get("matter", ""),
            "retainer": round(ret, 2), "hours": round(hrs, 2), "rate": round(rate, 2),
            "billed": billed, "duplicate_refund": refund, "net_billed": net,
            "remaining": remaining, "flags": flags,
        })
    totals = {k: round(v, 2) for k, v in totals.items()}
    if a.json:
        print(json.dumps({"matters": out, "totals": totals, "flagged": flagged}, ensure_ascii=False, indent=2))
    else:
        print(f"matters: {len(out)}  retainer: {totals['retainer']:.2f}  net billed: {totals['billed']:.2f}  remaining: {totals['remaining']:.2f}")
        for m in out:
            mark = "! " if m["flags"] else "  "
            print(f"{mark}{m['client']} / {m['matter']}: retainer {m['retainer']:.2f}, net billed {m['net_billed']:.2f}, remaining {m['remaining']:.2f}" + (f"  [{','.join(m['flags'])}]" if m["flags"] else ""))
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
