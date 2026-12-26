#!/usr/bin/env python3
"""Statically flag lock-heavy or destructive statements in a SQL migration file.

Usage:
  python3 migration_lock.py migration.sql [--dialect postgres|mysql] [--json]
Exit codes: 0 = no risky statement, 1 = at least one finding, 2 = input error.
Reads the file only; never connects to a database.
"""
import argparse
import json
import re
import sys

RULES = [
    ("L001", "HIGH", r"CREATE\s+(?:UNIQUE\s+)?INDEX\s+(?!CONCURRENTLY\b)",
     "CREATE INDEX without CONCURRENTLY blocks writes on the table (PostgreSQL)"),
    ("L002", "HIGH", r"ALTER\s+TABLE\s+\S+\s+ALTER\s+(?:COLUMN\s+)?\S+\s+(?:SET\s+DATA\s+)?TYPE\b",
     "ALTER COLUMN TYPE rewrites the whole table under an ACCESS EXCLUSIVE lock"),
    ("L003", "HIGH", r"ADD\s+CONSTRAINT\b(?![\s\S]*?NOT\s+VALID\b)",
     "ADD CONSTRAINT validates existing rows under lock; add NOT VALID then VALIDATE CONSTRAINT"),
    ("L004", "HIGH", r"\bDROP\s+(?:TABLE|COLUMN|SCHEMA|DATABASE)\b",
     "destructive DDL is irreversible; confirm a backup and a rollback plan"),
    ("L005", "HIGH", r"\bTRUNCATE\b", "TRUNCATE takes an ACCESS EXCLUSIVE lock and cannot be rolled back on MySQL"),
    ("L006", "HIGH", r"^\s*(?:UPDATE|DELETE)\b(?![^;]*\bWHERE\b)",
     "UPDATE/DELETE without WHERE touches every row"),
    ("L007", "MEDIUM", r"ALTER\s+TABLE\s+\S+\s+ADD\s+(?:COLUMN\s+)?\S+[^;]*\bDEFAULT\b",
     "ADD COLUMN with DEFAULT may rewrite the table on older PostgreSQL/MySQL versions"),
    ("L008", "MEDIUM", r"ALTER\s+TABLE\s+\S+\s+(?:RENAME|DROP\s+CONSTRAINT)\b",
     "rename or constraint drop breaks running code during deploy"),
    ("L009", "MEDIUM", r"CREATE\s+(?:UNIQUE\s+)?INDEX\s+CONCURRENTLY\b[\s\S]*?\bBEGIN\b|\bBEGIN\b[\s\S]*?CREATE\s+(?:UNIQUE\s+)?INDEX\s+CONCURRENTLY\b",
     "CREATE INDEX CONCURRENTLY cannot run inside a transaction block"),
    ("L010", "LOW", r"ALTER\s+TABLE\s+\S+\s+SET\s+(?:LOGGED|UNLOGGED)\b",
     "SET LOGGED/UNLOGGED rewrites the table"),
]


def strip_sql(text):
    """Blank out comments and string literals while keeping newlines and positions."""
    out, i, n = list(text), 0, len(text)
    while i < n:
        if text.startswith("--", i):
            j = text.find("\n", i)
            j = n if j == -1 else j
            for k in range(i, j):
                out[k] = " "
            i = j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j == -1 else j + 2
            for k in range(i, j):
                if out[k] != "\n":
                    out[k] = " "
            i = j
        elif text[i] in ("'", '"'):
            q = text[i]
            j = i + 1
            while j < n and text[j] != q:
                j += 2 if text[j] == "\\" else 1
            for k in range(i + 1, min(j, n)):
                if out[k] != "\n":
                    out[k] = " "
            i = j + 1
        else:
            i += 1
    return "".join(out)


def statements(clean):
    parts, start = [], 0
    depth = 0
    for i, ch in enumerate(clean):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(depth - 1, 0)
        elif ch == ";" and depth == 0:
            parts.append(clean[start:i + 1])
            start = i + 1
    if clean[start:].strip():
        parts.append(clean[start:])
    return [p for p in parts if p.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sql_path")
    ap.add_argument("--dialect", choices=["postgres", "mysql", "generic"], default="postgres")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        raw = open(a.sql_path, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if not raw.strip():
        print("error: empty SQL file", file=sys.stderr)
        return 2
    clean = strip_sql(raw)
    stmts = statements(clean)
    findings = []
    for idx, stmt in enumerate(stmts, start=1):
        up = stmt.upper()
        one_line = " ".join(stmt.split())[:120]
        for code, sev, pattern, msg in RULES:
            if re.search(pattern, up, flags=re.IGNORECASE | re.MULTILINE):
                findings.append({"statement": idx, "code": code, "severity": sev,
                                 "message": msg, "excerpt": one_line})

    if re.search(r"\bBEGIN\b", clean, re.IGNORECASE) and re.search(r"CREATE\s+(?:UNIQUE\s+)?INDEX\s+CONCURRENTLY", clean, re.IGNORECASE):
        if not any(f["code"] == "L009" for f in findings):
            findings.append({"statement": 0, "code": "L009", "severity": "MEDIUM",
                             "message": RULES[8][3], "excerpt": "BEGIN ... CREATE INDEX CONCURRENTLY"})
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    findings.sort(key=lambda f: (f["statement"], order[f["severity"]]))
    high = sum(1 for f in findings if f["severity"] == "HIGH")
    level = "HIGH" if high else ("MEDIUM" if any(f["severity"] == "MEDIUM" for f in findings) else ("LOW" if findings else "CLEAN"))
    result = {"dialect": a.dialect, "statements": len(stmts), "risk_level": level,
              "findings": findings, "flagged": bool(findings),
              "counts": {s: sum(1 for f in findings if f["severity"] == s) for s in ("HIGH", "MEDIUM", "LOW")}}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"{len(stmts)} statements, risk {level} ({result['counts']['HIGH']} high / {result['counts']['MEDIUM']} medium / {result['counts']['LOW']} low)")
        for f in findings:
            print(f"{f['severity']} {f['code']} stmt {f['statement']}: {f['message']}  | {f['excerpt']}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
