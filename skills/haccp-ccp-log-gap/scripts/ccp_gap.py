#!/usr/bin/env python3
"""Audit HACCP critical control point logs for out-of-limit readings and missing checks.

Usage:
  python3 ccp_gap.py ccps.csv logs.csv [--json]
Exit codes: 0 = all checks in limit and on schedule, 1 = violation or gap, 2 = input error.
ccps.csv columns: ccp_id,name,min,max,interval_hours
logs.csv columns: ccp_id,timestamp,value   (timestamp ISO 8601, e.g. 2026-12-26 08:00)
"""
import argparse
import csv
import datetime as dt
import json
import sys
from collections import defaultdict


def parse_ts(s):
    s = s.strip().replace("T", " ")
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return dt.datetime.strptime(s, fmt)
        except ValueError:
            pass
    raise ValueError(f"bad timestamp {s!r}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ccps_csv")
    ap.add_argument("logs_csv")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        with open(a.ccps_csv, newline="", encoding="utf-8-sig") as fh:
            ccp_rows = list(csv.DictReader(fh))
        with open(a.logs_csv, newline="", encoding="utf-8-sig") as fh:
            log_rows = list(csv.DictReader(fh))
        if not ccp_rows:
            raise ValueError("empty ccps.csv")
        for col in ("ccp_id", "name", "min", "max", "interval_hours"):
            if col not in ccp_rows[0]:
                raise ValueError(f"ccps.csv missing column {col}")
        if log_rows and any(c not in log_rows[0] for c in ("ccp_id", "timestamp", "value")):
            raise ValueError("logs.csv must have ccp_id,timestamp,value")
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    errors, ccps = [], {}
    for i, r in enumerate(ccp_rows, start=2):
        try:
            lo, hi = float(r["min"]), float(r["max"])
            iv = float(r["interval_hours"])
            if lo > hi or iv <= 0:
                raise ValueError("min>max or interval_hours<=0")
            ccps[r["ccp_id"].strip()] = {"name": r["name"].strip(), "min": lo, "max": hi, "interval_hours": iv}
        except ValueError as e:
            errors.append({"row": i, "file": "ccps.csv", "error": str(e)})

    logs = defaultdict(list)
    violations, unknown = [], []
    for i, r in enumerate(log_rows, start=2):
        cid = r["ccp_id"].strip()
        try:
            ts = parse_ts(r["timestamp"])
            val = float(r["value"])
        except ValueError as e:
            errors.append({"row": i, "file": "logs.csv", "error": str(e)})
            continue
        if cid not in ccps:
            unknown.append({"row": i, "ccp_id": cid})
            continue
        logs[cid].append((ts, val))
        spec = ccps[cid]
        if val < spec["min"] or val > spec["max"]:
            violations.append({"ccp_id": cid, "ccp_name": spec["name"], "timestamp": ts.isoformat(sep=" "),
                               "value": val, "limit": [spec["min"], spec["max"]],
                               "direction": "below" if val < spec["min"] else "above"})

    gaps, missing = [], []
    for cid, spec in sorted(ccps.items()):
        recs = sorted(logs.get(cid, []))
        if not recs:
            missing.append({"ccp_id": cid, "ccp_name": spec["name"]})
            continue
        for (t1, _), (t2, _) in zip(recs, recs[1:]):
            delta = (t2 - t1).total_seconds() / 3600.0
            if delta > spec["interval_hours"]:
                gaps.append({"ccp_id": cid, "ccp_name": spec["name"],
                             "from": t1.isoformat(sep=" "), "to": t2.isoformat(sep=" "),
                             "gap_hours": round(delta, 2), "required_interval_hours": spec["interval_hours"]})

    flagged = bool(violations or gaps or missing or unknown or errors)
    result = {"ccps": len(ccps), "logs": sum(len(v) for v in logs.values()),
              "out_of_limit": violations, "interval_gaps": gaps, "ccps_without_logs": missing,
              "unknown_ccp_rows": unknown, "row_errors": errors, "flagged": flagged}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"CCPs {len(ccps)}, logs {result['logs']}, out-of-limit {len(violations)}, gaps {len(gaps)}, missing {len(missing)}")
        for v in violations:
            print(f"VIOLATION {v['ccp_id']} {v['ccp_name']} at {v['timestamp']}: {v['value']} ({v['direction']} limit {v['limit']})")
        for g in gaps:
            print(f"GAP {g['ccp_id']} {g['ccp_name']}: {g['from']} -> {g['to']} ({g['gap_hours']}h > {g['required_interval_hours']}h)")
        for m in missing:
            print(f"MISSING {m['ccp_id']} {m['ccp_name']}: no log records")
        for u in unknown:
            print(f"UNKNOWN ccp_id row {u['row']}: {u['ccp_id']}")
        for e in errors:
            print(f"ERROR {e['file']} row {e['row']}: {e['error']}")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
