#!/usr/bin/env python3
"""Diff two bill-of-materials revisions and report direct and where-used impact.

Usage:
  python3 bom_impact.py old_bom.csv new_bom.csv [--json]
Exit codes: 0 = identical BOM, 1 = at least one difference, 2 = input error.
CSV columns: parent,component,qty   (one row per parent-component line)
Duplicate lines for the same parent/component are summed.
"""
import argparse
import csv
import json
import sys
from collections import defaultdict


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise ValueError(f"{path}: empty CSV")
    for col in ("parent", "component", "qty"):
        if col not in rows[0]:
            raise ValueError(f"{path}: missing column {col}")
    bom = defaultdict(dict)
    for i, r in enumerate(rows, start=2):
        p, c = r["parent"].strip(), r["component"].strip()
        if not p or not c:
            raise ValueError(f"{path} row {i}: blank parent or component")
        try:
            q = float(r["qty"])
        except ValueError:
            raise ValueError(f"{path} row {i}: qty is not numeric")
        if p == c:
            raise ValueError(f"{path} row {i}: component equals parent")
        bom[p][c] = round(bom[p].get(c, 0.0) + q, 6)
    return bom


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("old_csv")
    ap.add_argument("new_csv")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        old, new = load(a.old_csv), load(a.new_csv)
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    parents = sorted(set(old) | set(new))
    changes = []
    changed_components = set()
    for p in parents:
        o, n = old.get(p, {}), new.get(p, {})
        added = sorted(set(n) - set(o))
        removed = sorted(set(o) - set(n))
        qty_changed = []
        for c in sorted(set(o) & set(n)):
            if abs(o[c] - n[c]) > 1e-9:
                qty_changed.append({"component": c, "old_qty": o[c], "new_qty": n[c]})
        if added or removed or qty_changed:
            changes.append({"parent": p, "added": added, "removed": removed, "qty_changed": qty_changed})
            changed_components.update(added + removed + [x["component"] for x in qty_changed])

    # where-used: every parent containing a changed component, plus their ancestors
    parents_of = defaultdict(set)
    for p, comps in new.items():
        for c in comps:
            parents_of[c].add(p)
    for p, comps in old.items():
        for c in comps:
            parents_of[c].add(p)
    affected, frontier = set(), set(changed_components)
    while frontier:
        nxt = set()
        for c in frontier:
            for p in parents_of.get(c, ()):
                if p not in affected:
                    affected.add(p)
                    nxt.add(p)
        frontier = nxt

    added_total = sum(len(c["added"]) for c in changes)
    removed_total = sum(len(c["removed"]) for c in changes)
    qty_total = sum(len(c["qty_changed"]) for c in changes)
    flagged = bool(changes)
    result = {"parents_compared": len(parents), "parents_changed": len(changes),
              "added_lines": added_total, "removed_lines": removed_total, "qty_changes": qty_total,
              "changes": changes, "where_used_affected": sorted(affected), "flagged": flagged}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for c in changes:
            print(f"{c['parent']}: +{c['added']} -{c['removed']} qty {[(x['component'], x['old_qty'], x['new_qty']) for x in c['qty_changed']]}")
        if affected:
            print("where-used affected: " + ", ".join(sorted(affected)))
        if not changes:
            print("BOM identical")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
