#!/usr/bin/env python3
"""Explain cron expressions in plain English and print the next run times.

Usage:
  python3 cron_explain.py "*/15 9-17 * * 1-5" [--next 5] [--from "2026-01-01T09:00"] [--json]
  python3 cron_explain.py --file crontab.txt [--next 3]
Exit codes: 0 = ok, 2 = invalid expression or usage error.
"""
import argparse
import json
import re
import sys
from datetime import datetime, timedelta

MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
DOWS = {d: i for i, d in enumerate(["sun", "mon", "tue", "wed", "thu", "fri", "sat"], 0)}
FIELDS = [("minute", 0, 59), ("hour", 0, 23), ("day of month", 1, 31), ("month", 1, 12), ("day of week", 0, 6)]


class CronError(ValueError):
    pass


def parse_value(token, lo, hi, names=None):
    t = token.strip().lower()
    if names and t in names:
        return names[t]
    if not re.match(r"^\d+$", t):
        raise CronError(f"invalid value {token!r}")
    v = int(t)
    if v < lo or v > hi:
        raise CronError(f"value {v} out of range {lo}-{hi}")
    return v


def parse_field(expr, idx):
    name, lo, hi = FIELDS[idx]
    names = MONTHS if idx == 3 else (DOWS if idx == 4 else None)
    if idx == 4 and hi == 6:
        pass
    out = set()
    for part in expr.split(","):
        part = part.strip()
        if not part:
            raise CronError(f"empty item in {name} field")
        step = 1
        if "/" in part:
            base, step_s = part.split("/", 1)
            if not re.match(r"^\d+$", step_s) or int(step_s) == 0:
                raise CronError(f"invalid step in {name} field: {part!r}")
            step = int(step_s)
        else:
            base = part
        if base == "*" or base == "?":
            start, end = lo, hi
        elif "-" in base:
            a, b = base.split("-", 1)
            start, end = parse_value(a, lo, hi, names), parse_value(b, lo, hi, names)
            if start > end:
                raise CronError(f"reversed range in {name} field: {base!r}")
        else:
            start = end = parse_value(base, lo, hi, names)
            if step > 1:
                end = hi
        out.update(range(start, end + 1, step))
    # cron day-of-week allows 7 as Sunday
    if idx == 4 and 7 in out:
        out.discard(7)
        out.add(0)
    return out


def parse_cron(expr):
    parts = expr.split()
    if len(parts) != 5:
        raise CronError(f"expected 5 fields, got {len(parts)}: {expr!r}")
    sets = [parse_field(p, i) for i, p in enumerate(parts)]
    return sets


def explain(parts, sets):
    def fmt(vals, lo, hi, names=None):
        vals = sorted(vals)
        if len(vals) == hi - lo + 1:
            return "*"
        if names:
            return ",".join(names.get(v, str(v)) for v in vals)
        if len(vals) > 6:
            return f"{vals[0]}-{vals[-1]}"
        return ",".join(str(v) for v in vals)

    minute, hour, dom, mon, dow = sets
    bits = []
    if len(minute) == 60 and len(hour) == 24:
        bits.append("every minute")
    elif len(minute) == 60:
        bits.append(f"every minute during hours {fmt(hour, 0, 23)}")
    else:
        bits.append(f"at minute {fmt(minute, 0, 59)}")
        if len(hour) == 24:
            bits.append("of every hour")
        else:
            bits.append(f"past hour {fmt(hour, 0, 23)}")
    if len(mon) != 12:
        names = {i: k for k, i in MONTHS.items()}
        bits.append(f"in {fmt(mon, 1, 12, names)}")
    if len(dom) != 31 and len(dow) != 7:
        bits.append(f"on day {fmt(dom, 1, 31)} AND weekday {fmt(dow, 0, 6)} (cron ORs them when both are set)")
    elif len(dom) != 31:
        bits.append(f"on day of month {fmt(dom, 1, 31)}")
    elif len(dow) != 7:
        names = {i: k for k, i in DOWS.items()}
        bits.append(f"on weekday {fmt(dow, 0, 6, names)}")
    return " ".join(bits)


def next_runs(sets, start, count):
    minute, hour, dom, mon, dow = sets
    dom_any, dow_any = len(dom) == 31, len(dow) == 7
    t = (start + timedelta(minutes=1)).replace(second=0, microsecond=0)
    # skip ahead crudely by minute, bounded to 5 years
    limit = start + timedelta(days=366 * 5)
    out = []
    while len(out) < count:
        if t > limit:
            break
        if t.month in mon and t.hour in hour and t.minute in minute:
            d_ok = t.day in dom
            w_ok = (t.weekday() + 1) % 7 in dow  # python Monday=0 -> cron Sunday=0
            if dom_any and dow_any:
                day_ok = True
            elif dom_any:
                day_ok = w_ok
            elif dow_any:
                day_ok = d_ok
            else:
                day_ok = d_ok or w_ok
            if day_ok:
                out.append(t.isoformat(timespec="minutes"))
        # jump by minutes smartly: if hour doesn't match, jump to next hour
        if t.hour not in hour:
            t = (t + timedelta(hours=1)).replace(minute=0)
        elif t.minute not in minute:
            t += timedelta(minutes=1)
        else:
            t += timedelta(minutes=1)
    return out


def parse_start(s):
    if not s:
        return datetime.now()
    try:
        return datetime.fromisoformat(s)
    except ValueError:
        raise CronError(f"invalid --from datetime: {s!r} (use ISO like 2026-01-01T09:00)")


def analyze(expr, start, count):
    sets = parse_cron(expr)
    return {
        "expression": expr,
        "explanation": explain(expr.split(), sets),
        "fields": {name: sorted(s) for (name, _, _), s in zip(FIELDS, sets)},
        "day_or_semantics": len(sets[2]) != 31 and len(sets[4]) != 7,
        "next": next_runs(sets, start, count),
    }


def main():
    ap = argparse.ArgumentParser(description="Explain cron expressions and compute next runs.")
    ap.add_argument("expression", nargs="?", default="")
    ap.add_argument("--file", default="", help="crontab-style file: one expression (optionally 5 fields then command) per line")
    ap.add_argument("--next", type=int, default=5)
    ap.add_argument("--from", dest="start", default="")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    try:
        start = parse_start(args.start)
        results = []
        if args.file:
            for i, line in enumerate(open(args.file, encoding="utf-8"), 1):
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                m = re.match(r"^((?:\S+\s+){5})(.*)$", s)
                if not m:
                    results.append({"line": i, "raw": s, "error": "line does not start with 5 cron fields"})
                    continue
                expr = " ".join(m.group(1).split())
                try:
                    r = analyze(expr, start, args.next)
                    r.update({"line": i, "command": m.group(2).strip()})
                except CronError as exc:
                    r = {"line": i, "expression": expr, "error": str(exc), "command": m.group(2).strip()}
                results.append(r)
            if not results:
                print("error: no cron lines found", file=sys.stderr)
                return 2
            if args.json:
                print(json.dumps(results, ensure_ascii=False, indent=2))
            else:
                for r in results:
                    if "error" in r:
                        print(f"line {r['line']}: ERROR {r['error']}  ({r.get('expression', r.get('raw'))})")
                    else:
                        print(f"line {r['line']}: {r['expression']}  # {r.get('command', '')}")
                        print(f"  -> {r['explanation']}")
                        print(f"  next: {', '.join(r['next'])}")
            bad = [r for r in results if "error" in r]
            return 1 if bad else 0
        if not args.expression:
            print("error: provide an expression or --file", file=sys.stderr)
            return 2
        r = analyze(args.expression, start, args.next)
        if args.json:
            print(json.dumps(r, ensure_ascii=False, indent=2))
        else:
            print(r["explanation"])
            if r["day_or_semantics"]:
                print("note: both day-of-month and day-of-week are restricted; cron fires when EITHER matches.")
            print("next runs: " + ", ".join(r["next"]))
        return 0
    except CronError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
