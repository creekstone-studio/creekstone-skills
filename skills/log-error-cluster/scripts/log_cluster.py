#!/usr/bin/env python3
"""Cluster log lines into normalized templates and rank recurring errors.

Read-only, offline, Python standard library only.
Exit codes: 0 no error clusters, 1 error clusters found, 2 usage/input error.
"""
import argparse
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path

NORMALIZERS = [
    (re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"), "<UUID>"),
    (re.compile(r"\b\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?(?:Z|[+-]\d{2}:?\d{2})?\b"), "<TS>"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b"), "<IP>"),
    (re.compile(r"\b0x[0-9a-fA-F]+\b"), "<HEX>"),
    (re.compile(r"(?:/[\w.@+-]+){2,}"), "<PATH>"),
    (re.compile(r"\b\d+(?:\.\d+)?\b"), "<N>"),
]
ERROR_RE = re.compile(r"\b(ERROR|FATAL|CRITICAL|EXCEPTION|TRACEBACK|PANIC|SEVERE)\b", re.I)


def normalize(line):
    s = line.strip()
    for rx, repl in NORMALIZERS:
        s = rx.sub(repl, s)
    s = re.sub(r"\s+", " ", s)
    return s


def cluster(lines):
    groups = OrderedDict()
    for lineno, raw in enumerate(lines, 1):
        s = raw.rstrip("\n")
        if not s.strip():
            continue
        key = normalize(s)
        g = groups.get(key)
        if g is None:
            g = {"template": key, "count": 0, "first_line": lineno, "last_line": lineno,
                 "sample": s.strip(), "error": bool(ERROR_RE.search(s))}
            groups[key] = g
        g["count"] += 1
        g["last_line"] = lineno
        g["error"] = g["error"] or bool(ERROR_RE.search(s))
    return list(groups.values())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path", nargs="?", default="-", help="log file, or '-' for stdin")
    ap.add_argument("--min-count", type=int, default=2, help="minimum occurrences to report")
    ap.add_argument("--errors-only", action="store_true", help="only report error-level templates")
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.min_count < 1 or args.top < 1:
        print("--min-count and --top must be >= 1", file=sys.stderr)
        return 2
    try:
        if args.path == "-":
            lines = sys.stdin.read().splitlines()
        else:
            lines = Path(args.path).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as e:
        print(f"cannot read log: {e}", file=sys.stderr)
        return 2
    all_groups = cluster(lines)
    ranked = [g for g in all_groups if g["count"] >= args.min_count and (not args.errors_only or g["error"])]
    ranked.sort(key=lambda g: (g["error"], g["count"]), reverse=True)
    ranked = ranked[:args.top]
    error_clusters = [g for g in ranked if g["error"]]
    out = {
        "source": args.path, "lines": len(lines), "templates": len(all_groups),
        "reported": len(ranked), "error_clusters": len(error_clusters),
        "clusters": ranked,
    }
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"lines={len(lines)} templates={len(all_groups)} reported={len(ranked)} error_clusters={len(error_clusters)}")
        for g in ranked:
            print(f"  x{g['count']:<4} {'ERR ' if g['error'] else 'INFO'} L{g['first_line']}-{g['last_line']} {g['template'][:140]}")
    return 1 if error_clusters else 0


if __name__ == "__main__":
    sys.exit(main())
