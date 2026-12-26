#!/usr/bin/env python3
"""Map staffing gaps across shifts from a roster CSV.

Usage:
  python3 coverage_gap.py roster.csv [--json] [--min-rest 10]
Exit codes: 0 = every shift fully covered, 1 = at least one understaffed or invalid shift, 2 = input error.
CSV columns: shift_id,date,start,end,required_staff,assigned_staff
  start/end are HH:MM (24h); an end earlier than start is treated as crossing midnight.
"""
import argparse
import csv
import datetime as dt
import json
import sys

from collections import defaultdict


def minutes(hhmm):
    parts = str(hhmm).strip().split(":")
    if len(parts) != 2:
        raise ValueError(f"bad time {hhmm!r}")
    h, m = int(parts[0]), int(parts[1])
    if not (0 <= h <= 23 and 0 <= m <= 59):
        raise ValueError(f"bad time {hhmm!r}")
    return h * 60 + m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_path")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--min-rest", type=float, default=10.0, help="minimum hours between a person's shifts (needs optional 'employee' column)")
    a = ap.parse_args()
    try:
        with open(a.csv_path, newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        if not rows:
            raise ValueError("empty CSV")
        for col in ("shift_id", "date", "start", "end", "required_staff", "assigned_staff"):
            if col not in rows[0]:
                raise ValueError(f"missing column {col}")
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    errors, shifts, flagged = [], [], False
    for i, r in enumerate(rows, start=2):
        try:
            d = dt.date.fromisoformat(r["date"].strip())
            s, e = minutes(r["start"]), minutes(r["end"])
            req, asg = int(r["required_staff"]), int(r["assigned_staff"])
            if req < 0 or asg < 0:
                raise ValueError("negative staff count")
            if e <= s:
                e += 24 * 60
            dur = (e - s) / 60.0
            gap = req - asg
            flags = []
            if gap > 0:
                flags.append("UNDERSTAFFED")
            if gap < 0:
                flags.append("OVERSTAFFED")
            if dur < 1:
                flags.append("TOO_SHORT")
            if dur > 16:
                flags.append("TOO_LONG")
            if flags:
                flagged = True
            shifts.append({"shift_id": r["shift_id"].strip(), "date": d.isoformat(),
                           "start": r["start"].strip(), "end": r["end"].strip(), "hours": round(dur, 2),
                           "required": req, "assigned": asg, "gap": gap, "flags": flags,
                           "employees": [x.strip() for x in str(r.get("employee", "")).split(";") if x.strip()]})
        except ValueError as e:
            errors.append({"row": i, "error": str(e)})

    rest_violations = []
    if "employee" in rows[0]:
        by_emp = defaultdict(list)
        for s in shifts:
            for emp in s["employees"]:
                start_dt = dt.datetime.fromisoformat(s["date"] + "T" + s["start"])
                end_min = minutes(s["end"])
                st_min = minutes(s["start"])
                end_dt = dt.datetime.fromisoformat(s["date"] + "T" + s["end"])
                if end_min <= st_min:
                    end_dt += dt.timedelta(days=1)
                by_emp[emp].append((start_dt, end_dt, s["shift_id"]))
        for emp, ivs in sorted(by_emp.items()):
            ivs.sort()
            for (s1, e1, id1), (s2, e2, id2) in zip(ivs, ivs[1:]):
                rest = (s2 - e1).total_seconds() / 3600.0
                if rest < 0:
                    flagged = True
                    rest_violations.append({"employee": emp, "shifts": [id1, id2], "code": "OVERLAPPING_SHIFT", "hours": round(rest, 2)})
                elif rest < a.min_rest:
                    flagged = True
                    rest_violations.append({"employee": emp, "shifts": [id1, id2], "code": "REST_TOO_SHORT", "hours": round(rest, 2)})

    shifts.sort(key=lambda x: (x["date"], x["start"], x["shift_id"]))
    total_gap = sum(max(s["gap"], 0) for s in shifts)
    result = {"shifts": shifts, "understaffed_shifts": sum(1 for s in shifts if s["gap"] > 0),
              "total_missing_staff": total_gap, "rest_violations": rest_violations,
              "row_errors": errors, "flagged": flagged or bool(errors)}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for s in shifts:
            mark = "! " if s["flags"] else "  "
            print(f"{mark}{s['date']} {s['shift_id']}: {s['start']}-{s['end']} need {s['required']} have {s['assigned']} gap {s['gap']}" + (f" {','.join(s['flags'])}" if s["flags"] else ""))
        for v in rest_violations:
            print(f"REST {v['employee']}: {v['code']} between {v['shifts'][0]} and {v['shifts'][1]} ({v['hours']}h)")
        for er in errors:
            print(f"ERROR row {er['row']}: {er['error']}")
    return 1 if result["flagged"] else 0


if __name__ == "__main__":
    sys.exit(main())
