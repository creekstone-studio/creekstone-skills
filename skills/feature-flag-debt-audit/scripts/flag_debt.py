#!/usr/bin/env python3
"""Audit a feature-flag register for stale flags, missing owners and permanent debt.

Usage:
  python3 flag_debt.py flags.csv [--as-of YYYY-MM-DD] [--stale-days 90] [--max-age-days 365] [--json]
Exit codes: 0 = no flag debt, 1 = at least one flagged entry, 2 = input error.
CSV columns: flag_key,created_date,owner,last_evaluated_days_ago,permanent,usage_count[,environment]
  permanent: true/false/yes/no/1/0; usage_count = evaluations that actually matched the flag this period.
"""
import argparse
import csv
import datetime as dt
import json
import sys

D = dt.date
TRUE = {"true", "yes", "1", "y"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_path")
    ap.add_argument("--as-of", default=None)
    ap.add_argument("--stale-days", type=int, default=90)
    ap.add_argument("--max-age-days", type=int, default=365)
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
        for col in ("flag_key", "created_date", "owner", "last_evaluated_days_ago", "permanent", "usage_count"):
            if col not in rows[0]:
                raise ValueError(f"missing column {col}")
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    errors, flags, flagged = [], [], False
    for i, r in enumerate(rows, start=2):
        key = r["flag_key"].strip()
        try:
            created = D.fromisoformat(r["created_date"].strip())
            last_eval = int(str(r["last_evaluated_days_ago"]).strip())
            usage = int(str(r["usage_count"]).strip())
            if last_eval < 0 or usage < 0:
                raise ValueError("negative last_evaluated_days_ago or usage_count")
        except ValueError as e:
            errors.append({"row": i, "flag_key": key, "error": str(e)})
            continue
        age = (as_of - created).days
        if age < 0:
            errors.append({"row": i, "flag_key": key, "error": "created_date is in the future"})
            continue
        permanent = str(r["permanent"]).strip().lower() in TRUE
        owner = r["owner"].strip()
        fnd = []
        if last_eval > a.stale_days:
            fnd.append({"code": "STALE", "severity": "MEDIUM", "detail": f"not evaluated for {last_eval} days"})
        if not owner:
            fnd.append({"code": "NO_OWNER", "severity": "MEDIUM", "detail": "no owning team"})
        if usage == 0 and age >= 30:
            fnd.append({"code": "ZERO_USAGE", "severity": "HIGH", "detail": f"0 evaluations in register; flag is at least {age} days old"})
        if permanent:
            fnd.append({"code": "PERMANENT_FLAG", "severity": "MEDIUM", "detail": "declared permanent; must be a config value, not a rollout flag"})
        if age > a.max_age_days:
            fnd.append({"code": "OLD_FLAG", "severity": "LOW", "detail": f"{age} days old"})
        if fnd:
            flagged = True
        flags.append({"flag_key": key, "owner": owner, "created_date": created.isoformat(), "age_days": age,
                      "last_evaluated_days_ago": last_eval, "permanent": permanent, "usage_count": usage,
                      "environment": (r.get("environment") or "").strip(),
                      "debt_score": sum(3 if f["severity"] == "HIGH" else 2 if f["severity"] == "MEDIUM" else 1 for f in fnd),
                      "findings": fnd})

    flags.sort(key=lambda x: (-x["debt_score"], x["flag_key"]))
    result = {"as_of": as_of.isoformat(), "stale_days": a.stale_days, "max_age_days": a.max_age_days,
              "flags": flags, "debt_flags": sum(1 for f in flags if f["findings"]),
              "cleanup_candidates": [f["flag_key"] for f in flags if any(x["code"] == "ZERO_USAGE" for x in f["findings"])],
              "row_errors": errors, "flagged": flagged or bool(errors)}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for f in flags:
            mark = "! " if f["findings"] else "  "
            codes = ",".join(x["code"] for x in f["findings"])
            print(f"{mark}{f['flag_key']} (owner {f['owner'] or '-'}, age {f['age_days']}d): {codes or 'ok'}")
        for e in errors:
            print(f"ERROR row {e['row']}: {e['error']}")
    return 1 if result["flagged"] else 0


if __name__ == "__main__":
    sys.exit(main())
