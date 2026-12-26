#!/usr/bin/env python3
"""Recompute shift pay with overtime multipliers and flag suspicious timesheets.

Usage:
  python3 overtime_rules.py shifts.csv [--daily 8] [--weekly 40] [--json]
Exit codes: 0 = no overtime and no bad rows, 1 = overtime or flags found, 2 = input error.
CSV columns: employee,date,hours,day_type,hourly_rate
  day_type: workday | restday | holiday
Rules: workday hours beyond --daily at 1.5x; restday all hours at 2x;
       holiday all hours at 3x; workday hours beyond --weekly in a week flagged WEEKLY_OT.
"""
import argparse
import csv
import datetime as dt
import json
import sys
from collections import defaultdict

MULT = {"workday": 1.5, "restday": 2.0, "holiday": 3.0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_path")
    ap.add_argument("--daily", type=float, default=8.0)
    ap.add_argument("--weekly", type=float, default=40.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        with open(a.csv_path, newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        if not rows:
            raise ValueError("empty CSV")
        for col in ("employee", "date", "hours", "day_type", "hourly_rate"):
            if col not in rows[0]:
                raise ValueError(f"missing column {col}")
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    emp = defaultdict(lambda: {"regular_hours": 0.0, "ot_hours": 0.0, "regular_pay": 0.0,
                               "ot_pay": 0.0, "weekly": defaultdict(float)})
    flags, errors = [], []
    for i, r in enumerate(rows, start=2):
        name = r["employee"].strip()
        try:
            d = dt.date.fromisoformat(r["date"].strip())
            hrs = float(r["hours"])
            rate = float(r["hourly_rate"])
        except ValueError:
            errors.append({"row": i, "employee": name, "error": "bad date/hours/hourly_rate"})
            continue
        kind = r["day_type"].strip().lower()
        if hrs < 0 or rate < 0:
            errors.append({"row": i, "employee": name, "error": "negative hours or rate"})
            continue
        if kind not in MULT:
            flags.append({"row": i, "employee": name, "code": "UNKNOWN_DAY_TYPE", "detail": kind})
            continue
        if hrs > 16:
            flags.append({"row": i, "employee": name, "code": "SHIFT_OVER_16H", "detail": f"{hrs}h on {d}"})
        e = emp[name]
        if kind == "workday":
            reg = min(hrs, a.daily)
            ot = max(hrs - a.daily, 0.0)
            e["regular_hours"] += reg
            e["ot_hours"] += ot
            e["regular_pay"] += reg * rate
            e["ot_pay"] += ot * rate * 1.5
            iso = d.isocalendar()
            e["weekly"][f"{iso[0]}-W{iso[1]:02d}"] += hrs
        else:
            e["ot_hours"] += hrs
            e["ot_pay"] += hrs * rate * MULT[kind]

    employees, flagged = [], bool(flags or errors)
    for name in sorted(emp):
        e = emp[name]
        weekly_flags = [wk for wk, h in sorted(e["weekly"].items()) if h > a.weekly]
        if weekly_flags:
            flagged = True
        if e["ot_hours"] > 0:
            flagged = True
        employees.append({
            "employee": name,
            "regular_hours": round(e["regular_hours"], 2), "overtime_hours": round(e["ot_hours"], 2),
            "regular_pay": round(e["regular_pay"], 2), "overtime_pay": round(e["ot_pay"], 2),
            "total_pay": round(e["regular_pay"] + e["ot_pay"], 2),
            "weekly_over_limit": weekly_flags,
        })
    result = {"daily_limit": a.daily, "weekly_limit": a.weekly, "employees": employees,
              "flags": flags, "row_errors": errors, "flagged": flagged}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for x in employees:
            print(f"{x['employee']}: regular {x['regular_hours']}h / OT {x['overtime_hours']}h, total pay {x['total_pay']:.2f}" + (f"  WEEKLY_OVER {x['weekly_over_limit']}" if x["weekly_over_limit"] else ""))
        for f in flags:
            print(f"FLAG row {f['row']} {f['employee']}: {f['code']} {f['detail']}")
        for er in errors:
            print(f"ERROR row {er['row']}: {er['error']}")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
