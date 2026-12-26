#!/usr/bin/env python3
"""Audit UGC marketing asset rights: expiry, payment status and channel authorisation.

Usage:
  python3 rights_ledger.py rights.csv [--as-of YYYY-MM-DD] [--warn-days 30] [--json]
Exit codes: 0 = every licence active and complete, 1 = expired/expiring/unpaid/unauthorised, 2 = input error.
CSV columns: asset_id,creator,licensed_channels,license_start,license_end,payment_status[,used_channels]
  licensed_channels / used_channels: semicolon separated channel names.
"""
import argparse
import csv
import datetime as dt
import json
import sys

D = dt.date
PAID = {"paid", "settled", "已付", "已结清"}


def split(s):
    return {x.strip().lower() for x in str(s or "").split(";") if x.strip()}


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
        for col in ("asset_id", "creator", "licensed_channels", "license_start", "license_end", "payment_status"):
            if col not in rows[0]:
                raise ValueError(f"missing column {col}")
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    errors, assets, flagged = [], [], False
    for i, r in enumerate(rows, start=2):
        aid = r["asset_id"].strip()
        licensed = split(r["licensed_channels"])
        used = split(r.get("used_channels", ""))
        flags = []
        try:
            start = D.fromisoformat(r["license_start"].strip()) if r["license_start"].strip() else None
            end = D.fromisoformat(r["license_end"].strip()) if r["license_end"].strip() else None
        except ValueError:
            errors.append({"row": i, "asset_id": aid, "error": "license dates must be YYYY-MM-DD"})
            continue
        if end is None:
            flags.append("MISSING_END_DATE")
            days_left = None
        elif end < as_of:
            flags.append("EXPIRED")
            days_left = (end - as_of).days
        else:
            days_left = (end - as_of).days
            if days_left <= a.warn_days:
                flags.append("EXPIRING_SOON")
        if start and end and end < start:
            flags.append("END_BEFORE_START")
        if str(r["payment_status"]).strip().lower() not in PAID:
            flags.append("PAYMENT_PENDING")
        if not licensed:
            flags.append("NO_LICENSED_CHANNEL")
        unauthorised = sorted(used - licensed) if used else []
        if unauthorised:
            flags.append("CHANNEL_NOT_LICENSED")
        if flags:
            flagged = True
        assets.append({"asset_id": aid, "creator": r["creator"].strip(),
                       "licensed_channels": sorted(licensed), "used_channels": sorted(used),
                       "unauthorised_channels": unauthorised,
                       "license_start": start.isoformat() if start else None,
                       "license_end": end.isoformat() if end else None,
                       "days_left": days_left, "payment_status": r["payment_status"].strip(),
                       "flags": flags})

    assets.sort(key=lambda x: (x["license_end"] is None, x["license_end"] or "", x["asset_id"]))
    result = {"as_of": as_of.isoformat(), "warn_days": a.warn_days, "assets": assets,
              "flagged_assets": sum(1 for x in assets if x["flags"]),
              "row_errors": errors, "flagged": flagged or bool(errors)}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for x in assets:
            mark = "! " if x["flags"] else "  "
            print(f"{mark}{x['asset_id']} ({x['creator']}): ends {x['license_end']}, pay {x['payment_status']}" + (f" [{','.join(x['flags'])}]" if x["flags"] else ""))
            if x["unauthorised_channels"]:
                print(f"    unauthorised channels: {', '.join(x['unauthorised_channels'])}")
        for e in errors:
            print(f"ERROR row {e['row']}: {e['error']}")
    return 1 if result["flagged"] else 0


if __name__ == "__main__":
    sys.exit(main())
