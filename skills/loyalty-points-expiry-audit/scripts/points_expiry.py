#!/usr/bin/env python3
"""Audit loyalty point lots for expiry, FIFO redemption and outstanding liability.

Usage:
  python3 points_expiry.py points.csv [--as-of YYYY-MM-DD] [--warn-days 30] [--json]
Exit codes: 0 = no expired and nothing expiring soon, 1 = expired/expiring points found, 2 = input error.
CSV columns: member_id,earned_date,points,expiry_months,redeemed_points
  points: points earned in this lot; redeemed_points: points redeemed from this member's lots
  (applied FIFO against the oldest lots on the redemption date order of earned_date).
"""
import argparse
import csv
import datetime as dt
import json
import sys
from collections import defaultdict

D = dt.date


def add_months(d, months):
    y = d.year + (d.month - 1 + months) // 12
    m = (d.month - 1 + months) % 12 + 1
    day = min(d.day, [31, 29 if y % 4 == 0 and (y % 100 != 0 or y % 400 == 0) else 28,
                      31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1])
    return D(y, m, day)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_path")
    ap.add_argument("--as-of", default=None)
    ap.add_argument("--warn-days", type=int, default=30)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        as_of = D.fromisoformat(a.as_of) if a.as_of else D.today()
    except ValueError:
        print("error: --as-of must be YYYY-MM-DD", file=sys.stderr)
        return 2
    try:
        with open(a.csv_path, newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        if not rows:
            raise ValueError("empty CSV")
        for col in ("member_id", "earned_date", "points", "expiry_months", "redeemed_points"):
            if col not in rows[0]:
                raise ValueError(f"missing column {col}")
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    errors, lots_by_member = [], defaultdict(list)
    for i, r in enumerate(rows, start=2):
        try:
            earned = D.fromisoformat(r["earned_date"].strip())
            points = float(r["points"])
            months = int(str(r["expiry_months"]).strip())
            redeemed = float(r["redeemed_points"] or 0)
            if points < 0 or redeemed < 0 or months <= 0:
                raise ValueError("points/redeemed must be >= 0 and expiry_months > 0")
        except ValueError as e:
            errors.append({"row": i, "error": str(e)})
            continue
        lots_by_member[r["member_id"].strip()].append({
            "earned_date": earned, "points": points, "expiry_months": months,
            "redeemed": redeemed, "expires_on": add_months(earned, months)})

    members, expired_total, expiring_total, outstanding_total = [], 0.0, 0.0, 0.0
    flags_any = False
    for mid, lots in sorted(lots_by_member.items()):
        lots.sort(key=lambda x: x["earned_date"])
        remaining = [x["points"] for x in lots]
        # apply this member's redeemed total FIFO across lots
        redeemed_total = lots[0]["redeemed"] if len({x["redeemed"] for x in lots}) == 1 else sum(x["redeemed"] for x in lots)
        to_redeem = redeemed_total
        for idx, lot in enumerate(lots):
            if to_redeem <= 0:
                break
            if lot["expires_on"] < as_of:
                continue
            use = min(remaining[idx], to_redeem)
            remaining[idx] -= use
            to_redeem -= use
        member_out = {"member_id": mid, "lots": [], "expired_points": 0.0,
                      "expiring_soon_points": 0.0, "outstanding_points": 0.0}
        for lot, rem in zip(lots, remaining):
            if lot["expires_on"] < as_of:
                expired = round(rem, 2)
                state = "EXPIRED"
            else:
                expired = 0.0
                state = "ACTIVE"
                if (lot["expires_on"] - as_of).days <= a.warn_days:
                    state = "EXPIRING_SOON"
            member_out["lots"].append({"earned_date": lot["earned_date"].isoformat(),
                                       "expires_on": lot["expires_on"].isoformat(),
                                       "points": round(lot["points"], 2), "remaining": round(rem, 2),
                                       "state": state})
            if state == "EXPIRED":
                member_out["expired_points"] += expired
            elif state == "EXPIRING_SOON" and rem > 0:
                member_out["expiring_soon_points"] += rem
                flags_any = True
            if state == "ACTIVE":
                member_out["outstanding_points"] += rem
        if member_out["expired_points"] > 0:
            flags_any = True
        if to_redeem > 1e-9:
            errors.append({"member_id": mid, "error": f"redeemed {redeemed_total} exceeds active lots by {to_redeem}"})
        expired_total += member_out["expired_points"]
        expiring_total += member_out["expiring_soon_points"]
        outstanding_total += member_out["outstanding_points"]
        members.append(member_out)

    result = {"as_of": as_of.isoformat(), "warn_days": a.warn_days, "members": members,
              "expired_points": round(expired_total, 2), "expiring_soon_points": round(expiring_total, 2),
              "outstanding_points": round(outstanding_total, 2), "row_errors": errors, "flagged": flags_any}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"as of {as_of.isoformat()}: expired {expired_total:.0f}, expiring <= {a.warn_days}d {expiring_total:.0f}, outstanding {outstanding_total:.0f}")
        for m in members:
            for lot in m["lots"]:
                if lot["state"] != "ACTIVE" and lot["remaining"] > 0:
                    print(f"{lot['state']} {m['member_id']}: {lot['remaining']:.0f} pts from {lot['earned_date']} expire {lot['expires_on']}")
        for e in errors:
            print(f"ERROR {e}")
    return 1 if result["flagged"] else 0


if __name__ == "__main__":
    sys.exit(main())
