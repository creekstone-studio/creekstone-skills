#!/usr/bin/env python3
"""csv-schema-profile: profile CSV columns (types, nulls, cardinality, top values) offline."""
import argparse
import csv
import datetime as dt
import json
import re
import sys
from collections import Counter
from pathlib import Path

INT_RE = re.compile(r"^[+-]?\d+$")
FLOAT_RE = re.compile(r"^[+-]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?$")
BOOL_VALS = {"true", "false", "yes", "no", "0", "1"}


def guess_type(v):
    if INT_RE.match(v):
        return "int"
    if FLOAT_RE.match(v):
        return "float"
    if v.lower() in BOOL_VALS:
        return "bool"
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            dt.datetime.strptime(v, fmt)
            return "date"
        except ValueError:
            pass
    return "string"


def main():
    ap = argparse.ArgumentParser(description="Profile CSV columns without external dependencies")
    ap.add_argument("file", help="CSV file")
    ap.add_argument("--top", type=int, default=3, help="top values per column (default 3)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    path = Path(args.file)
    if not path.is_file():
        print(f"file not found: {path}", file=sys.stderr)
        return 2
    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.reader(fh)
        try:
            header = next(reader)
        except StopIteration:
            print("empty csv", file=sys.stderr)
            return 2
        rows = list(reader)
    findings = []
    dup_headers = [h for h, c in Counter(header).items() if c > 1]
    if dup_headers:
        findings.append(dict(code="P001", severity="HIGH", message="duplicate header: " + ", ".join(dup_headers)))
    bad_width = sum(1 for r in rows if len(r) != len(header))
    if bad_width:
        findings.append(dict(code="P002", severity="MEDIUM",
                             message=f"{bad_width} rows do not match header width {len(header)}"))
    cols = []
    for idx, name in enumerate(header):
        vals = [r[idx] if idx < len(r) else "" for r in rows]
        non_empty = [v for v in vals if v.strip() != ""]
        types = Counter(guess_type(v) for v in non_empty)
        top_type = types.most_common(1)[0][0] if types else "empty"
        if len(types) > 1 and non_empty:
            minor = sum(c for t, c in types.items() if t != top_type)
            if minor / len(non_empty) >= 0.02:
                findings.append(dict(code="P003", severity="LOW", column=name,
                                     message=f"mixed types in '{name}': {dict(types)}"))
        null_rate = (len(vals) - len(non_empty)) / len(vals) if vals else 0.0
        if null_rate >= 0.5 and vals:
            findings.append(dict(code="P004", severity="LOW", column=name,
                                 message=f"column '{name}' is {null_rate:.0%} empty"))
        freq = Counter(non_empty)
        cols.append(dict(name=name, inferred_type=top_type, non_empty=len(non_empty),
                         null_rate=round(null_rate, 4), unique=len(freq),
                         unique_rate=round(len(freq) / len(non_empty), 4) if non_empty else 0.0,
                         top_values=[[v, c] for v, c in freq.most_common(args.top)]))
    report = dict(file=str(path), rows=len(rows), columns=len(header), profile=cols, findings=findings)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"file={path.name} rows={len(rows)} columns={len(header)} findings={len(findings)}")
        print(f"  {'column':<22} {'type':<8} {'null':>7} {'unique':>8}  top")
        for c in cols:
            top = ", ".join(f"{v}:{n}" for v, n in c["top_values"][:2])
            print(f"  {c['name']:<22} {c['inferred_type']:<8} {c['null_rate']:>6.0%} "
                  f"{c['unique_rate']:>7.0%}  {top[:50]}")
        for f in findings:
            print(f"  [{f['severity']}] {f['code']} {f['message']}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
