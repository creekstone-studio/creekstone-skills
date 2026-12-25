#!/usr/bin/env python3
"""iso-date-calc: parse ISO-8601 timestamps, compute differences, offsets and shifts."""
import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone

ISO_RE = re.compile(
    r"^(\d{4})-(\d{2})-(\d{2})"
    r"(?:[T ](\d{2}):(\d{2})(?::(\d{2})(?:\.(\d+))?)?"
    r"(Z|[+-]\d{2}:?\d{2})?)?$"
)
SHIFT_RE = re.compile(r"^([+-]?\d+(?:\.\d+)?)\s*(s|m|h|d|w|mo|y)$", re.I)
UNIT_SECONDS = {"s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800}


def parse_iso(text):
    m = ISO_RE.match(text.strip())
    if not m:
        raise ValueError(f"not an ISO-8601 date/timestamp: {text!r}")
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    hh, mm, ss = int(m.group(4) or 0), int(m.group(5) or 0), int(m.group(6) or 0)
    frac = m.group(7) or ""
    micro = int((frac + "000000")[:6]) if frac else 0
    tz = m.group(8)
    aware = tz is not None
    if tz == "Z":
        tzinfo = timezone.utc
    elif tz:
        sign = 1 if tz[0] == "+" else -1
        body = tz[1:].replace(":", "")
        oh, om = int(body[:2]), int(body[2:])
        if oh > 23 or om > 59:
            raise ValueError(f"invalid timezone offset {tz!r}")
        tzinfo = timezone(sign * timedelta(hours=oh, minutes=om))
    else:
        tzinfo = None
    return datetime(y, mo, d, hh, mm, ss, micro, tzinfo=tzinfo), aware


def shift(dt, expr):
    m = SHIFT_RE.match(expr.strip())
    if not m:
        raise ValueError(f"invalid shift expression {expr!r} (examples: 2d, -3w, 6h, 1mo, 1y)")
    amount = float(m.group(1))
    unit = m.group(2).lower()
    if unit in UNIT_SECONDS:
        return dt + timedelta(seconds=amount * UNIT_SECONDS[unit])
    if unit == "mo":
        total = (dt.year * 12 + (dt.month - 1)) + int(amount)
        y, mo = divmod(total, 12)
        mo += 1
        day = min(dt.day, 28)
        for cand in range(31, 27, -1):
            try:
                return dt.replace(year=y, month=mo, day=cand)
            except ValueError:
                continue
        return dt.replace(year=y, month=mo, day=day)
    if unit == "y":
        y = dt.year + int(amount)
        try:
            return dt.replace(year=y)
        except ValueError:
            return dt.replace(year=y, day=28)
    raise ValueError(f"unknown unit {unit!r}")


def meta(dt, aware):
    return {
        "iso": dt.isoformat(),
        "weekday": dt.strftime("%A"),
        "iso_week": dt.isocalendar()[1],
        "day_of_year": dt.timetuple().tm_yday,
        "timezone_aware": aware,
    }


def main():
    ap = argparse.ArgumentParser(description="ISO-8601 date arithmetic and timezone conversion.")
    ap.add_argument("values", nargs="+", help="one timestamp, or two timestamps with --diff")
    ap.add_argument("--diff", action="store_true", help="compute the difference between two timestamps")
    ap.add_argument("--add", default="", help="shift the timestamp (e.g. 2d, -3w, 1mo, 1y)")
    ap.add_argument("--tz", default="", help="convert to a fixed offset, e.g. +08:00 or Z")
    ap.add_argument("--json", action="store_true", help="emit structured JSON")
    args = ap.parse_args()

    findings = []
    try:
        if args.diff:
            if len(args.values) != 2:
                raise ValueError("--diff requires exactly two timestamps")
            a, aw_a = parse_iso(args.values[0])
            b, aw_b = parse_iso(args.values[1])
            if aw_a != aw_b:
                findings.append(dict(code="D002", severity="INFO",
                                     message="comparing a timezone-aware value with a naive value"))
                aa, bb = a.replace(tzinfo=timezone.utc), b.replace(tzinfo=timezone.utc)
            else:
                aa, bb = a, b
            delta = bb - aa
            total = delta.total_seconds()
            result = {
                "start": meta(a, aw_a),
                "end": meta(b, aw_b),
                "difference": {
                    "seconds": total,
                    "hours": round(total / 3600, 4),
                    "days": round(total / 86400, 4),
                    "signed": total >= 0,
                    "iso_duration": ("-" if total < 0 else "") + f"PT{abs(total):.0f}S",
                },
                "findings": findings,
            }
        else:
            if len(args.values) != 1:
                raise ValueError("provide a single timestamp unless --diff is used")
            dt, aware = parse_iso(args.values[0])
            if not aware:
                findings.append(dict(code="D001", severity="INFO",
                                     message="no timezone offset supplied; naive timestamp assumed"))
            if args.add:
                dt = shift(dt, args.add)
            if args.tz:
                tz = args.tz.strip()
                if tz.upper() == "Z":
                    target = timezone.utc
                else:
                    m = re.match(r"^([+-])(\d{2}):?(\d{2})$", tz)
                    if not m:
                        raise ValueError(f"invalid --tz offset {tz!r}")
                    sign = 1 if m.group(1) == "+" else -1
                    target = timezone(sign * timedelta(hours=int(m.group(2)), minutes=int(m.group(3))))
                dt = dt.replace(tzinfo=timezone.utc) if not aware else dt
                dt = dt.astimezone(target)
                aware = True
            result = {"timestamp": meta(dt, aware), "shift": args.add, "findings": findings}
    except (ValueError, OverflowError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if args.diff:
            d = result["difference"]
            print(f"seconds={d['seconds']:.0f} hours={d['hours']} days={d['days']}")
        else:
            print(result["timestamp"]["iso"])
            print(f"weekday={result['timestamp']['weekday']} iso_week={result['timestamp']['iso_week']} "
                  f"day_of_year={result['timestamp']['day_of_year']}")
        for f in findings:
            print(f"[{f['code']}] {f['message']}", file=sys.stderr)
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())
