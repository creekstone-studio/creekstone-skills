#!/usr/bin/env python3
"""Compute calibration due dates from an instrument register and flag overdue items.

Usage:
  python3 calibration_due.py instruments.csv [--as-of YYYY-MM-DD] [--warn-days 30] [--json]
Exit codes: 0 = nothing overdue or due soon, 1 = overdue/due soon/missing data, 2 = input error.
CSV columns: instrument_id,name,last_calibrated,interval_days[,location]
"""
import argparse
import csv
import datetime as dt
import json
import sys

D = dt.date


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
        for col in ("instrument_id", "name", "last_calibrated", "interval_days"):
            if col not in rows[0]:
                raise ValueError(f"missing column {col}")
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    errors, out, flagged = [], [], False
    for i, r in enumerate(rows, start=2):
        iid = r["instrument_id"].strip()
        raw = r["last_calibrated"].strip()
        try:
            interval = int(str(r["interval_days"]).strip())
            if interval <= 0:
                raise ValueError("interval_days must be positive")
        except ValueError as e:
            errors.append({"row": i, "instrument_id": iid, "error": str(e)})
            continue
        if not raw:
            flagged = True
            out.append({"instrument_id": iid, "name": r["name"].strip(), "status": "MISSING_DATE",
                        "last_calibrated": None, "interval_days": interval, "due_date": None,
                        "days_left": None, "location": r.get("location", "")})
            continue
        try:
            last = D.fromisoformat(raw)
        except ValueError:
            errors.append({"row": i, "instrument_id": iid, "error": "last_calibrated must be YYYY-MM-DD"})
            continue
        if last > as_of:
            errors.append({"row": i, "instrument_id": iid, "error": "last_calibrated is in the future"})
            continue
        due = last + dt.timedelta(days=interval)
        days_left = (due - as_of).days
        if days_left < 0:
            status = "OVERDUE"
        elif days_left <= a.warn_days:
            status = "DUE_SOON"
        else:
            status = "OK"
        if status != "OK":
            flagged = True
        out.append({"instrument_id": iid, "name": r["name"].strip(), "status": status,
                    "last_calibrated": last.isoformat(), "interval_days": interval,
                    "due_date": due.isoformat(), "days_left": days_left, "location": r.get("location", "")})

    out.sort(key=lambda x: (x["due_date"] is None, x["due_date"] or "", x["instrument_id"]))
    result = {"as_of": as_of.isoformat(), "warn_days": a.warn_days, "instruments": out,
              "overdue": sum(1 for x in out if x["status"] == "OVERDUE"),
              "due_soon": sum(1 for x in out if x["status"] == "DUE_SOON"),
              "row_errors": errors, "flagged": flagged or bool(errors)}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"as of {as_of.isoformat()}: overdue {result['overdue']}, due soon {result['due_soon']}")
        for x in out:
            if x["status"] != "OK":
                print(f"! {x['instrument_id']} {x['name']}: {x['status']}" + (f" due {x['due_date']}" if x["due_date"] else ""))
        for e in errors:
            print(f"ERROR row {e['row']}: {e['error']}")
    return 1 if result["flagged"] else 0


if __name__ == "__main__":
    sys.exit(main())
