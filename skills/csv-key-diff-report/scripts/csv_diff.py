#!/usr/bin/env python3
"""Diff two CSV files by key column(s) and print added / removed / changed rows.

Usage:
  python3 csv_diff.py old.csv new.csv [--key col[,col]] [--json] [--max-rows 20]
Exit codes: 0 = identical by key, 1 = differences found, 2 = usage error.
"""
import argparse
import csv
import json
import sys
from pathlib import Path


def load_keyed(path, key_cols):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            raise ValueError(f"empty csv: {path}")
        fields = list(reader.fieldnames)
        for k in key_cols:
            if k not in fields:
                raise ValueError(f"key column {k!r} not in {path} columns: {fields}")
        table, dups = {}, []
        for i, row in enumerate(reader, 2):
            row = {h: (row.get(h) if row.get(h) is not None else "") for h in fields}
            kv = tuple(row[k] for k in key_cols)
            if kv in table:
                dups.append({"key": list(kv), "line": i})
                continue
            table[kv] = row
        return fields, table, dups


def main():
    ap = argparse.ArgumentParser(description="Keyed CSV diff.")
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--key", default="", help="comma-separated key columns (default: first column)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-rows", type=int, default=20)
    args = ap.parse_args()

    try:
        with open(args.old, newline="", encoding="utf-8-sig") as fh:
            first = csv.DictReader(fh)
            old_fields = list(first.fieldnames or [])
            old_rows = list(first)
        with open(args.new, newline="", encoding="utf-8-sig") as fh:
            second = csv.DictReader(fh)
            new_fields = list(second.fieldnames or [])
            new_rows = list(second)
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    key_cols = [k.strip() for k in args.key.split(",") if k.strip()] or old_fields[:1]
    if not old_fields or not new_fields:
        print("error: one of the CSV files has no header", file=sys.stderr)
        return 2
    try:
        fields_o, map_o, dup_o = load_keyed(args.old, key_cols)
        fields_n, map_n, dup_n = load_keyed(args.new, key_cols)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    added_keys = [k for k in map_n if k not in map_o]
    removed_keys = [k for k in map_o if k not in map_n]
    compared_fields = [f for f in fields_o if f in fields_n and f not in key_cols]
    changed = []
    for k in map_o:
        if k not in map_n:
            continue
        diffs = {}
        for f in compared_fields:
            if map_o[k][f] != map_n[k][f]:
                diffs[f] = {"old": map_o[k][f], "new": map_n[k][f]}
        if diffs:
            changed.append({"key": list(k), "changes": diffs})

    result = {
        "old_rows": len(map_o), "new_rows": len(map_n), "key": key_cols,
        "added": [{"key": list(k), "row": map_n[k]} for k in added_keys],
        "removed": [{"key": list(k), "row": map_o[k]} for k in removed_keys],
        "changed": changed,
        "columns_added": [f for f in fields_n if f not in fields_o],
        "columns_removed": [f for f in fields_o if f not in fields_n],
        "duplicate_keys_old": dup_o, "duplicate_keys_new": dup_n,
    }
    diff_count = len(added_keys) + len(removed_keys) + len(changed)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"key: {', '.join(key_cols)}  rows: {len(map_o)} -> {len(map_n)}")
        print(f"added: {len(added_keys)}  removed: {len(removed_keys)}  changed: {len(changed)}")
        if result["columns_added"]:
            print(f"columns added: {', '.join(result['columns_added'])}")
        if result["columns_removed"]:
            print(f"columns removed: {', '.join(result['columns_removed'])}")
        if dup_o or dup_n:
            print(f"duplicate keys: old={len(dup_o)} new={len(dup_n)} (first kept)")
        if added_keys:
            print("\nADDED:")
            for k in added_keys[: args.max_rows]:
                print(f"  + {dict(zip(key_cols, k))}")
        if removed_keys:
            print("\nREMOVED:")
            for k in removed_keys[: args.max_rows]:
                print(f"  - {dict(zip(key_cols, k))}")
        if changed:
            print("\nCHANGED:")
            for c in changed[: args.max_rows]:
                parts = "; ".join(f"{f}: {d['old']!r} -> {d['new']!r}" for f, d in c["changes"].items())
                print(f"  ~ {dict(zip(key_cols, c['key']))}  {parts}")
        if diff_count == 0 and not result["columns_added"] and not result["columns_removed"]:
            print("no differences")
    return 1 if diff_count else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
