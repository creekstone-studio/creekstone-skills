#!/usr/bin/env python3
"""Compare two JSON documents key by key and report added, removed and changed paths.

Read-only, offline, Python standard library only.
Exit codes: 0 identical, 1 differences found, 2 unreadable JSON.
"""
import argparse
import json
import sys
from pathlib import Path


def flatten(value, prefix="$", out=None):
    out = {} if out is None else out
    if isinstance(value, dict):
        if not value:
            out[prefix] = {}
        for k, v in value.items():
            key = str(k).replace("~", "~0").replace("/", "~1")
            flatten(v, f"{prefix}.{key}" if prefix != "$" else f"$.{key}", out)
    elif isinstance(value, list):
        if not value:
            out[prefix] = []
        for i, v in enumerate(value):
            flatten(v, f"{prefix}[{i}]", out)
    else:
        out[prefix] = value
    return out


def diff(old, new, ignore=()):
    a, b = flatten(old), flatten(new)
    a = {k: v for k, v in a.items() if not any(k.startswith(p) for p in ignore)}
    b = {k: v for k, v in b.items() if not any(k.startswith(p) for p in ignore)}
    added = sorted(k for k in b if k not in a)
    removed = sorted(k for k in a if k not in b)
    changed = []
    for k in sorted(set(a) & set(b)):
        if a[k] != b[k] or type(a[k]) is not type(b[k]):
            changed.append({"path": k, "old": a[k], "new": b[k],
                            "type_changed": type(a[k]) is not type(b[k])})
    return {"added": added, "removed": removed, "changed": changed}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("old", help="old JSON file")
    ap.add_argument("new", help="new JSON file")
    ap.add_argument("--ignore", nargs="*", default=[], help="path prefixes to ignore, e.g. $.meta")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        old = json.loads(Path(args.old).read_text(encoding="utf-8-sig"))
        new = json.loads(Path(args.new).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        print(f"cannot read JSON: {e}", file=sys.stderr)
        return 2
    d = diff(old, new, args.ignore)
    total = len(d["added"]) + len(d["removed"]) + len(d["changed"])
    out = {"old": args.old, "new": args.new, "total": total, **d}
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"total={total} added={len(d['added'])} removed={len(d['removed'])} changed={len(d['changed'])}")
        for label, items in (("ADDED", d["added"]), ("REMOVED", d["removed"])):
            for p in items:
                print(f"  {label:<8} {p}")
        for c in d["changed"]:
            print(f"  CHANGED  {c['path']}: {c['old']!r} -> {c['new']!r}")
    return 0 if not total else 1


if __name__ == "__main__":
    sys.exit(main())
