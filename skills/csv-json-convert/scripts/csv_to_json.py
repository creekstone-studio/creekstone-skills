#!/usr/bin/env python3
"""csv-json-convert: convert CSV to JSON or NDJSON with type inference and quality findings."""
import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path

INT_RE = re.compile(r"^[+-]?\d+$")
FLOAT_RE = re.compile(r"^[+-]?(?:\d+\.\d*|\.\d+)(?:[eE][+-]?\d+)?$|^[+-]?\d+[eE][+-]?\d+$")


def infer(value):
    v = value.strip()
    if v == "":
        return None
    if INT_RE.match(v):
        return int(v)
    if FLOAT_RE.match(v):
        return float(v)
    if v.lower() in ("true", "false"):
        return v.lower() == "true"
    if v.lower() in ("null", "none"):
        return None
    return value


def main():
    ap = argparse.ArgumentParser(description="Convert CSV to JSON with type inference and quality checks.")
    ap.add_argument("source", help="CSV file path, or '-' for stdin")
    ap.add_argument("--delimiter", default=",", help="single-character delimiter (default: ,)")
    ap.add_argument("--no-infer", action="store_true", help="keep every value as a string")
    ap.add_argument("--ndjson", action="store_true", help="emit one JSON object per line in default mode")
    ap.add_argument("--indent", type=int, default=2, help="indentation for default JSON output")
    ap.add_argument("--json", action="store_true", help="emit structured conversion report including rows")
    args = ap.parse_args()

    if len(args.delimiter) != 1:
        print("error: --delimiter must be a single character", file=sys.stderr)
        return 2
    try:
        if args.source == "-":
            text = sys.stdin.read()
            label = "<stdin>"
        else:
            text = Path(args.source).read_bytes().decode("utf-8")
            label = Path(args.source).name
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    had_bom = text.startswith("\ufeff")
    findings = []
    if had_bom:
        findings.append(dict(code="C001", severity="INFO", message="UTF-8 BOM stripped from header"))
    reader = csv.reader(io.StringIO(text.lstrip("\ufeff")), delimiter=args.delimiter)
    try:
        header = next(reader)
    except StopIteration:
        print("error: empty CSV", file=sys.stderr)
        return 2

    if not header or all(not c.strip() for c in header):
        print("error: empty header row", file=sys.stderr)
        return 2
    seen = set()
    for i, col in enumerate(header):
        key = col.strip()
        if key in seen:
            findings.append(dict(code="C002", severity="MEDIUM",
                                 message=f"duplicate header column {col!r} at index {i}"))
        seen.add(key)
        if not key:
            findings.append(dict(code="C003", severity="MEDIUM", message=f"blank header at index {i}"))

    rows = []
    width = len(header)
    for lineno, raw in enumerate(reader, start=2):
        if not raw or all(not c.strip() for c in raw):
            findings.append(dict(code="C004", severity="INFO", message=f"blank line at {lineno}"))
            continue
        if len(raw) != width:
            findings.append(dict(code="C005", severity="HIGH",
                                 message=f"line {lineno} has {len(raw)} fields, expected {width}"))
        padded = (raw + [""] * width)[:width]
        obj = {}
        for k, v in zip(header, padded):
            obj[k] = v if args.no_infer else infer(v)
        rows.append(obj)

    types = {}
    for row in rows:
        for k, v in row.items():
            types.setdefault(k, set()).add("null" if v is None else type(v).__name__)

    if args.json:
        print(json.dumps({
            "source": label,
            "columns": header,
            "row_count": len(rows),
            "column_types": {k: sorted(v) for k, v in types.items()},
            "rows": rows,
            "findings": findings,
        }, ensure_ascii=False, indent=2))
    elif args.ndjson:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False))
    else:
        print(json.dumps(rows, ensure_ascii=False, indent=args.indent))
    for f in findings:
        print(f"[{f['code']}] {f['message']}", file=sys.stderr)
    return 1 if any(f["severity"] == "HIGH" for f in findings) else (0 if not findings else 1)


if __name__ == "__main__":
    sys.exit(main())
