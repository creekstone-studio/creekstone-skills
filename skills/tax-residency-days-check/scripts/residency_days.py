#!/usr/bin/env python3
"""Count days present per person, country and calendar year from stay records.

Usage:
  python3 residency_days.py stays.csv [--threshold 183] [--json]
Exit codes: 0 = nobody at or above threshold, 1 = at least one over threshold, 2 = input error.
CSV columns: person,country,date_in,date_out  (dates YYYY-MM-DD, both ends inclusive).
"""
import argparse
import csv
import datetime as dt
import json
import sys
from collections import defaultdict

D = dt.date


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_path")
    ap.add_argument("--threshold", type=int, default=183)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.threshold < 1:
        print("error: --threshold must be positive", file=sys.stderr)
        return 2
    try:
        with open(a.csv_path, newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        if not rows:
            raise ValueError("empty CSV")
        for col in ("person", "country", "date_in", "date_out"):
            if col not in rows[0]:
                raise ValueError(f"missing column {col}")
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    days = defaultdict(set)  # (person, country, year) -> set of dates
    errors, warnings = [], []
    for i, r in enumerate(rows, start=2):
        try:
            din = D.fromisoformat(r["date_in"].strip())
            dout = D.fromisoformat(r["date_out"].strip())
        except ValueError:
            errors.append({"row": i, "error": "invalid date (need YYYY-MM-DD)"})
            continue
        if dout < din:
            errors.append({"row": i, "error": "date_out before date_in"})
            continue
        if (dout - din).days > 366 * 3:
            warnings.append({"row": i, "warning": "stay longer than 3 years; split it into shorter stays"})
        person, country = r["person"].strip(), r["country"].strip()
        d = din
        while d <= dout:
            days[(person, country, d.year)].add(d)
            d += dt.timedelta(days=1)

    summary, flagged = [], False
    for (person, country, year), ds in sorted(days.items()):
        n = len(ds)
        over = n >= a.threshold
        if over:
            flagged = True
        summary.append({"person": person, "country": country, "year": year,
                        "days": n, "threshold": a.threshold,
                        "remaining_before_threshold": max(a.threshold - n, 0),
                        "over_threshold": over})

    # tie-breaker hint: a person over threshold in two or more countries in the same year
    per_person_year = defaultdict(list)
    for s in summary:
        if s["over_threshold"]:
            per_person_year[(s["person"], s["year"])].append(s["country"])
    tie_breakers = [{"person": p, "year": y, "countries": sorted(cs),
                     "note": "review treaty tie-breaker rules (permanent home, centre of vital interests, habitual abode, nationality)"}
                    for (p, y), cs in sorted(per_person_year.items()) if len(cs) > 1]

    result = {"threshold": a.threshold, "countries": summary, "tie_breaker_review": tie_breakers,
              "row_errors": errors, "warnings": warnings, "flagged": flagged or bool(errors)}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for s in summary:
            flag = "  OVER" if s["over_threshold"] else ""
            print(f"{s['person']} | {s['country']} | {s['year']}: {s['days']} days{flag}")
        for t in tie_breakers:
            print(f"TIE-BREAKER {t['person']} {t['year']}: {', '.join(t['countries'])}")
        for e in errors:
            print(f"ERROR row {e['row']}: {e['error']}")
    return 1 if result["flagged"] else 0


if __name__ == "__main__":
    sys.exit(main())
