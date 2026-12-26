#!/usr/bin/env python3
"""Detect time/location conflicts and missing isolation measures in work permits.

Usage:
  python3 permit_conflict.py permits.csv [--as-of YYYY-MM-DD] [--json]
Exit codes: 0 = no conflict and all permits complete, 1 = conflicts or missing measures, 2 = input error.
CSV columns: permit_id,work_type,location,start,end,isolations[,status]
  start/end: ISO 8601 local datetime (YYYY-MM-DD HH:MM or YYYY-MM-DDTHH:MM).
  isolations: semicolon separated tags such as gas_test;fire_watch;lockout;attendant.
  work_type: general | hot_work | confined_space | electrical | height.
"""
import argparse
import csv
import datetime as dt
import json
import sys
from itertools import combinations

REQUIRED = {
    "general": [],
    "hot_work": ["gas_test", "fire_watch"],
    "confined_space": ["gas_test", "ventilation", "attendant"],
    "electrical": ["lockout"],
    "height": ["barricade"],
}


def parse_dt(s):
    s = s.strip().replace("T", " ")
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return dt.datetime.strptime(s, fmt)
        except ValueError:
            pass
    raise ValueError(f"bad datetime {s!r}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_path")
    ap.add_argument("--as-of", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        as_of = parse_dt(a.as_of + " 00:00") if a.as_of else dt.datetime.now()
    except ValueError:
        print("error: --as-of must be YYYY-MM-DD", file=sys.stderr)
        return 2
    try:
        with open(a.csv_path, newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        if not rows:
            raise ValueError("empty CSV")
        for col in ("permit_id", "work_type", "location", "start", "end", "isolations"):
            if col not in rows[0]:
                raise ValueError(f"missing column {col}")
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    permits, errors, flagged = [], [], False
    for i, r in enumerate(rows, start=2):
        pid = r["permit_id"].strip()
        wt = r["work_type"].strip().lower()
        try:
            s, e = parse_dt(r["start"]), parse_dt(r["end"])
        except ValueError as e2:
            errors.append({"row": i, "permit_id": pid, "error": str(e2)})
            continue
        if e <= s:
            errors.append({"row": i, "permit_id": pid, "error": "end must be after start"})
            continue
        if wt not in REQUIRED:
            errors.append({"row": i, "permit_id": pid, "error": f"unknown work_type {wt}"})
            continue
        tags = {x.strip().lower() for x in str(r["isolations"]).split(";") if x.strip()}
        missing = sorted(set(REQUIRED[wt]) - tags)
        status = r.get("status", "active").strip().lower() or "active"
        expired = e < as_of
        flags = []
        if missing:
            flags.append("MISSING_ISOLATION")
        if expired and status == "active":
            flags.append("EXPIRED_BUT_ACTIVE")
        if flags:
            flagged = True
        permits.append({"permit_id": pid, "work_type": wt, "location": r["location"].strip(),
                        "start": s.isoformat(sep=" "), "end": e.isoformat(sep=" "),
                        "status": status, "isolations": sorted(tags), "missing": missing,
                        "flags": flags,
                        "_s": s, "_e": e})

    conflicts = []
    for p1, p2 in combinations(permits, 2):
        if p1["location"].lower() != p2["location"].lower():
            continue
        if p1["_e"] <= p2["_s"] or p2["_e"] <= p1["_s"]:
            continue
        both_need_isolation = p1["work_type"] != "general" or p2["work_type"] != "general"
        code = "SIMULTANEOUS_CONFLICT" if both_need_isolation else "OVERLAP"
        conflicts.append({"location": p1["location"], "permits": [p1["permit_id"], p2["permit_id"]],
                          "code": code, "overlap_from": max(p1["_s"], p2["_s"]).isoformat(sep=" "),
                          "overlap_to": min(p1["_e"], p2["_e"]).isoformat(sep=" ") or None,
                          "types": [p1["work_type"], p2["work_type"]]})
    if conflicts:
        flagged = True
    for p in permits:
        p.pop("_s"), p.pop("_e")

    result = {"permits": permits, "conflicts": conflicts,
              "missing_measures": [{"permit_id": p["permit_id"], "missing": p["missing"]} for p in permits if p["missing"]],
              "row_errors": errors, "flagged": flagged or bool(errors)}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for p in permits:
            mark = "! " if p["flags"] else "  "
            print(f"{mark}{p['permit_id']} {p['work_type']} @ {p['location']} {p['start']} -> {p['end']}" + (f" missing {','.join(p['missing'])}" if p["missing"] else ""))
        for c in conflicts:
            print(f"CONFLICT {c['code']} @ {c['location']}: {c['permits'][0]} vs {c['permits'][1]} ({c['overlap_from']} -> {c['overlap_to']})")
        for e in errors:
            print(f"ERROR row {e['row']}: {e['error']}")
    return 1 if result["flagged"] else 0


if __name__ == "__main__":
    sys.exit(main())
