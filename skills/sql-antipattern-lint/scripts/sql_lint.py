#!/usr/bin/env python3
"""Lint SQL files for common correctness, performance and injection pitfalls.

Read-only, offline, Python standard library only.
Exit codes: 0 clean, 1 errors found, 2 usage/input error.
"""
import argparse
import json
import re
import sys
from pathlib import Path

RULES = [
    ("S001", "error", re.compile(r"\bSELECT\s+\*", re.I), "SELECT * breaks when columns are added; list columns explicitly"),
    ("S002", "error", re.compile(r"\b(UPDATE|DELETE)\s+(?!.*\bWHERE\b)", re.I | re.S), "UPDATE/DELETE without WHERE affects every row"),
    ("S003", "warning", re.compile(r"\bINSERT\s+INTO\s+\w+\s+VALUES\b", re.I), "INSERT without an explicit column list is fragile to schema changes"),
    ("S004", "error", re.compile(r"(=|<>|!=)\s*NULL\b|\bNULL\s*(=|<>|!=)", re.I), "Comparing with NULL yields UNKNOWN; use IS NULL / IS NOT NULL"),
    ("S005", "warning", re.compile(r"\bNOT\s+IN\s*\(\s*SELECT\b", re.I), "NOT IN with a nullable subquery returns no rows; prefer NOT EXISTS"),
    ("S006", "warning", re.compile(r"\bLIKE\s+['\"]?%", re.I), "Leading wildcard LIKE cannot use a normal B-tree index"),
    ("S007", "error", re.compile(r"\|\|\s*(?:user|input|param|request|name)\w*", re.I), "String concatenation of SQL fragments is an injection risk; bind parameters"),
    ("S008", "info", re.compile(r"\bSELECT\b(?!.*\bLIMIT\b)", re.I | re.S), "SELECT without LIMIT may return unbounded rows"),
]


def split_statements(text):
    stmts = []
    buf = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("--") or s.startswith("#"):
            continue
        buf.append(line)
        joined = "\n".join(buf)
        if ";" in joined:
            parts = joined.split(";")
            for part in parts[:-1]:
                if part.strip():
                    stmts.append(part.strip())
            buf = [parts[-1]]
    if "\n".join(buf).strip():
        stmts.append("\n".join(buf).strip())
    return stmts


def strip_comments(stmt):
    stmt = re.sub(r"/\*.*?\*/", " ", stmt, flags=re.S)
    stmt = re.sub(r"--[^\n]*", " ", stmt)
    return stmt


def lint(stmt):
    clean = strip_comments(stmt)
    out = []
    for code, sev, rx, msg in RULES:
        if rx.search(clean):
            out.append({"code": code, "severity": sev, "message": msg})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path", nargs="?", default="-", help="SQL file, or '-' for stdin")
    ap.add_argument("--strict", action="store_true", help="also fail on warnings")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        text = sys.stdin.read() if args.path == "-" else Path(args.path).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        print(f"cannot read SQL: {e}", file=sys.stderr)
        return 2
    stmts = split_statements(text)
    findings = []
    for idx, s in enumerate(stmts, 1):
        for f in lint(s):
            f["statement"] = idx
            f["preview"] = " ".join(s.split())[:110]
            findings.append(f)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    out = {"source": args.path, "statements": len(stmts), "errors": errors,
           "warnings": warnings, "findings": findings}
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"statements={len(stmts)} errors={errors} warnings={warnings}")
        for f in findings:
            print(f"  #{f['statement']} [{f['severity']:<7}] {f['code']} {f['message']}")
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
