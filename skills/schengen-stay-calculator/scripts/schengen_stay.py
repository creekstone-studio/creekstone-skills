#!/usr/bin/env python3
"""Check Schengen 90-days-in-any-180-day-window compliance from travel stays.

Usage:
  python3 schengen_stay.py stays.csv [--as-of YYYY-MM-DD] [--window 180] [--limit 90] [--json]
Exit codes: 0 = within limits, 1 = overstay detected, 2 = input error.
CSV columns: person,entry,exit   (YYYY-MM-DD, both dates inclusive; exit = date of departure)
If --as-of is given and falls inside an ongoing stay, that stay is evaluated up to --as-of.
"""
import argparse
import csv
import datetime as dt
import json
import sys
from collections import defaultdict

D = dt.date


def parse(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise ValueError("empty CSV")
    for col in ("person", "entry", "exit"):
        if col not in rows[0]:
            raise ValueError(f"missing column {col}")
    stays = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for i, r in enumerate(csv.DictReader(fh), start=2):
            try:
                s = D.fromisoformat(r["entry"].strip())
                e = D.fromisoformat(r["exit"].strip())
                if e < s:
                    raise ValueError("exit before entry")
            except ValueError as ex:
                raise ValueError(f"row {i}: {ex}")
            stays[r["person"].strip()].append((s, e))
    return stays


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_path")
    ap.add_argument("--as-of", default=None)
    ap.add_argument("--window", type=int, default=180)
    ap.add_argument("--limit", type=int, default=90)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        as_of = D.fromisoformat(a.as_of) if a.as_of else None
    except ValueError:
        print("error: --as-of must be YYYY-MM-DD", file=sys.stderr)
        return 2
    if a.window < 1 or a.limit < 1 or a.limit > a.window:
        print("error: need 1 <= limit <= window", file=sys.stderr)
        return 2
    try:
        stays = parse(a.csv_path)
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    people, flagged = [], False
    for person, intervals in sorted(stays.items()):
        intervals.sort()
        days = set()
        for s, e in intervals:
            if as_of and s > as_of:
                continue
            d = s
            end = min(e, as_of) if as_of else e
            while d <= end:
                days.add(d)
                d += dt.timedelta(days=1)
        if not days:
            people.append({"person": person, "stays": len(intervals), "days_present": 0,
                           "overstay": False, "max_days_in_window": 0,
                           "window_ending_on": None, "remaining_in_window": a.limit})
            continue
        ordered = sorted(days)
        # sliding window over sorted present days: any span of `window` calendar days contains at most `limit`
        max_days, worst_end, overstay, excess = 0, None, False, 0
        left = 0
        for right, day in enumerate(ordered):
            while (day - ordered[left]).days >= a.window:
                left += 1
            cnt = right - left + 1
            if cnt > max_days:
                max_days, worst_end = cnt, day
            if cnt > a.limit:
                overstay = True
                excess = max(excess, cnt - a.limit)
        anchor = as_of or ordered[-1]
        win_start = anchor - dt.timedelta(days=a.window - 1)
        used_window = sum(1 for d in ordered if win_start <= d <= anchor)
        if overstay:
            flagged = True
        people.append({"person": person, "stays": len(intervals), "days_present": len(days),
                       "overstay": overstay, "excess_days": excess,
                       "max_days_in_window": max_days, "window_ending_on": worst_end.isoformat() if worst_end else None,
                       "days_used_in_current_window": used_window,
                       "remaining_in_window": max(a.limit - used_window, 0),
                       "limit": a.limit, "window_days": a.window})

    result = {"as_of": as_of.isoformat() if as_of else None, "limit": a.limit, "window_days": a.window,
              "people": people, "flagged": flagged}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for p in people:
            mark = "OVERSTAY " if p["overstay"] else ""
            print(f"{mark}{p['person']}: {p['days_present']} days present, max {p['max_days_in_window']} in any {a.window}-day window, {p['remaining_in_window']} left" + (f" (exceeds by {p['excess_days']})" if p["overstay"] else ""))
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
