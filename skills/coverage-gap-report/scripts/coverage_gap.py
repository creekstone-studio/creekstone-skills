#!/usr/bin/env python3
"""Rank low-coverage files and uncovered line ranges from a Cobertura coverage.xml.

Read-only, offline, Python standard library only.
Exit codes: 0 all files meet threshold, 1 some below threshold, 2 bad input.
"""
import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def ranges(nums):
    out = []
    for n in sorted(nums):
        if out and out[-1][1] + 1 == n:
            out[-1][1] = n
        else:
            out.append([n, n])
    return [f"{a}-{b}" if a != b else str(a) for a, b in out]


def parse_cobertura(path):
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError) as e:
        raise ValueError(f"cannot parse Cobertura XML: {e}")
    files = {}
    for cls in root.iter("class"):
        fname = cls.get("filename")
        if not fname:
            continue
        entry = files.setdefault(fname, {"covered": set(), "missed": set()})
        lines = cls.find("lines")
        if lines is None:
            continue
        for line in lines.findall("line"):
            num = line.get("number")
            hits = line.get("hits")
            if num is None or hits is None:
                continue
            try:
                n, h = int(num), int(hits)
            except ValueError:
                continue
            (entry["covered"] if h > 0 else entry["missed"]).add(n)
    out = []
    for fname, data in sorted(files.items()):
        total = len(data["covered"] | data["missed"])
        missed = sorted(data["missed"] - data["covered"])
        pct = round(100.0 * len(data["covered"]) / total, 1) if total else 100.0
        out.append({"file": fname, "lines": total, "covered": len(data["covered"]),
                    "missed": len(missed), "coverage_pct": pct,
                    "uncovered_ranges": ranges(missed), "risk": round(len(missed) * (1 - pct / 100), 1)})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("xml", nargs="?", default="coverage.xml", help="Cobertura coverage.xml")
    ap.add_argument("--min-coverage", type=float, default=80.0, help="fail any file below this percent")
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        rows = parse_cobertura(args.xml)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 2
    rows.sort(key=lambda r: (-r["risk"], r["coverage_pct"], r["file"]))
    below = [r for r in rows if r["coverage_pct"] < args.min_coverage]
    out = {"source": args.xml, "min_coverage": args.min_coverage, "files": len(rows),
           "below_threshold": len(below), "ranked": rows[:args.top]}
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"files={len(rows)} below_threshold={len(below)} (min={args.min_coverage}%)")
        for r in rows[:args.top]:
            print(f"  {r['coverage_pct']:5.1f}%  missed={r['missed']:<4} {r['file']}  lines={','.join(r['uncovered_ranges'][:8])}")
    return 1 if below else 0


if __name__ == "__main__":
    sys.exit(main())
