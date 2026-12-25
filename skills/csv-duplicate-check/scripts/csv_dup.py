#!/usr/bin/env python3
"""csv-duplicate-check: detect duplicate rows, key collisions and blank keys in a CSV file."""
import argparse
import csv
import io
import json
import sys
from collections import defaultdict
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description="Find duplicate rows and primary-key collisions in CSV.")
    ap.add_argument("source", help="CSV file path, or '-' for stdin")
    ap.add_argument("--key", default="", help="comma-separated primary key columns (default: all columns)")
    ap.add_argument("--delimiter", default=",")
    ap.add_argument("--ignore-case", action="store_true", help="compare key values case-insensitively")
    ap.add_argument("--json", action="store_true", help="emit structured JSON report")
    args = ap.parse_args()
    if len(args.delimiter) != 1:
        print("error: --delimiter must be a single character", file=sys.stderr)
        return 2
    try:
        text = sys.stdin.read() if args.source == "-" else Path(args.source).read_text(
            encoding="utf-8-sig", newline="")
        label = "<stdin>" if args.source == "-" else Path(args.source).name
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    reader = csv.reader(io.StringIO(text.lstrip("\ufeff")), delimiter=args.delimiter)
    try:
        header = next(reader)
    except StopIteration:
        print("error: empty CSV", file=sys.stderr)
        return 2

    findings = []
    seen_header = set()
    for i, col in enumerate(header):
        if col in seen_header:
            findings.append(dict(code="D004", severity="MEDIUM", message=f"duplicate header column {col!r} at {i}"))
        seen_header.add(col)
    key_cols = [c.strip() for c in args.key.split(",") if c.strip()] if args.key else list(header)
    missing = [c for c in key_cols if c not in header]
    if missing:
        print(f"error: key column(s) not in header: {', '.join(missing)}", file=sys.stderr)
        return 2
    idx = [header.index(c) for c in key_cols]

    groups = defaultdict(list)
    total = 0
    for lineno, row in enumerate(reader, start=2):
        if not row or all(not c.strip() for c in row):
            continue
        total += 1
        key_vals = [(row[i] if i < len(row) else "").strip() for i in idx]
        if args.ignore_case:
            key_vals = [v.lower() for v in key_vals]
        key = tuple(key_vals)
        if any(v == "" for v in key_vals):
            findings.append(dict(code="D003", severity="HIGH", line=lineno,
                                 message="blank value in primary key column(s)"))
        groups[key].append((lineno, row))

    duplicates = []
    for key, items in sorted(groups.items(), key=lambda kv: kv[1][0][0]):
        if len(items) < 2:
            continue
        lines = [ln for ln, _ in items]
        payloads = {tuple((r + [""] * len(header))[:len(header)]) for _, r in items}
        exact = len(payloads) == 1
        code = "D001" if exact else "D002"
        findings.append(dict(code=code, severity="HIGH", lines=lines,
                             message=f"{'identical duplicate' if exact else 'key collision with differing values'} "
                                     f"for key {list(key)} on lines {lines}"))
        duplicates.append({"key": list(key), "lines": lines, "exact": exact, "variants": len(payloads)})

    report = {"source": label, "columns": header, "key_columns": key_cols,
              "row_count": total, "unique_keys": len(groups),
              "duplicate_groups": duplicates, "findings": findings}
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"{label}: rows={total} unique_keys={len(groups)} duplicate_groups={len(duplicates)}")
        for f in findings:
            print(f"  [{f['code']}] {f['message']}")
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())
