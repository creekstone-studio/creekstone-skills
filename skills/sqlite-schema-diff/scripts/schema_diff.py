#!/usr/bin/env python3
"""Diff two SQLite database schemas and sketch the migration SQL.

Usage:
  python3 schema_diff.py old.db new.db [--json] [--sql]
Exit codes: 0 = schemas match, 1 = differences found, 2 = usage/open error.
"""
import argparse
import json
import re
import sqlite3
import sys


def norm_default(v):
    if v is None:
        return None
    return re.sub(r"\s+", " ", str(v)).strip()


def read_schema(path):
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        cur = con.cursor()
        cur2 = con.cursor()
        tables = {}
        for name, sql in cur.execute(
            "SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall():
            cols = {}
            for row in cur2.execute(f"PRAGMA table_info('{name}')").fetchall():
                # cid, name, type, notnull, dflt_value, pk
                cols[row[1]] = {
                    "type": (row[2] or "").upper(),
                    "notnull": bool(row[3]),
                    "default": norm_default(row[4]),
                    "pk": bool(row[5]),
                }
            tables[name] = {"columns": cols, "sql": sql}
        indexes = {}
        for name, tbl, sql in cur.execute(
            "SELECT name, tbl_name, sql FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%' AND sql IS NOT NULL"
        ).fetchall():
            indexes[name] = {"table": tbl, "sql": sql}
        return {"tables": tables, "indexes": indexes}
    finally:
        con.close()


def q(name):
    return '"' + name.replace('"', '""') + '"'


def compare(old, new):
    res = {"tables_added": [], "tables_removed": [], "tables_changed": [], "indexes_added": [], "indexes_removed": []}
    ot, nt = old["tables"], new["tables"]
    res["tables_added"] = sorted(set(nt) - set(ot))
    res["tables_removed"] = sorted(set(ot) - set(nt))
    for name in sorted(set(ot) & set(nt)):
        oc, nc = ot[name]["columns"], nt[name]["columns"]
        ch = {"table": name, "columns_added": [], "columns_removed": [], "columns_changed": []}
        for c in sorted(set(nc) - set(oc)):
            ch["columns_added"].append({"name": c, **nc[c]})
        for c in sorted(set(oc) - set(nc)):
            ch["columns_removed"].append({"name": c, **oc[c]})
        for c in sorted(set(oc) & set(nc)):
            a, b = oc[c], nc[c]
            diff = {}
            for k in ("type", "notnull", "default", "pk"):
                if a[k] != b[k]:
                    diff[k] = {"old": a[k], "new": b[k]}
            if diff:
                ch["columns_changed"].append({"name": c, "diff": diff})
        if ch["columns_added"] or ch["columns_removed"] or ch["columns_changed"]:
            res["tables_changed"].append(ch)
    res["indexes_added"] = sorted(set(new["indexes"]) - set(old["indexes"]))
    res["indexes_removed"] = sorted(set(old["indexes"]) - set(new["indexes"]))
    return res


def migration_sql(new, diff):
    lines = []
    for t in diff["tables_added"]:
        sql = (new["tables"][t]["sql"] or "").strip()
        if sql:
            lines.append(sql.rstrip(";") + ";")
    for ch in diff["tables_changed"]:
        for col in ch["columns_added"]:
            parts = [f"ALTER TABLE {q(ch['table'])} ADD COLUMN {q(col['name'])} {col['type']}".rstrip()]
            if col["notnull"] and col["default"] is None:
                lines.append(f"-- manual: {col['name']} is NOT NULL without default; add DEFAULT or backfill first")
            else:
                if col["notnull"]:
                    parts.append("NOT NULL")
                if col["default"] is not None:
                    parts.append(f"DEFAULT {col['default']}")
                lines.append(" ".join(parts) + ";")
        for col in ch["columns_removed"]:
            lines.append(f"-- manual: DROP COLUMN {col['name']} needs SQLite >= 3.35 or a table rebuild")
        for col in ch["columns_changed"]:
            lines.append(f"-- manual: change column {col['name']} in {ch['table']} ({', '.join(col['diff'])}) needs a table rebuild")
    for i in diff["indexes_added"]:
        sql = (new["indexes"][i]["sql"] or "").strip()
        if sql:
            lines.append(sql.rstrip(";") + ";")
    for i in diff["indexes_removed"]:
        lines.append(f"DROP INDEX {q(i)};")
    for t in diff["tables_removed"]:
        lines.append(f"-- destructive: table {t} removed (DROP TABLE IF EXISTS {q(t)};)")
    return lines


def main():
    ap = argparse.ArgumentParser(description="SQLite schema diff and migration sketch.")
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--sql", action="store_true", help="print migration SQL sketch")
    args = ap.parse_args()

    try:
        old = read_schema(args.old)
        new = read_schema(args.new)
    except (sqlite3.Error, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    diff = compare(old, new)
    lines = migration_sql(new, diff)
    diff["migration_sql"] = lines
    has_diff = any(diff[k] for k in ("tables_added", "tables_removed", "tables_changed", "indexes_added", "indexes_removed"))

    if args.json:
        print(json.dumps(diff, ensure_ascii=False, indent=2))
    else:
        print(f"tables: {len(old['tables'])} -> {len(new['tables'])}")
        if diff["tables_added"]:
            print("added tables: " + ", ".join(diff["tables_added"]))
        if diff["tables_removed"]:
            print("removed tables: " + ", ".join(diff["tables_removed"]))
        for ch in diff["tables_changed"]:
            print(f"changed table {ch['table']}:")
            for c in ch["columns_added"]:
                print(f"  + {c['name']} {c['type']}")
            for c in ch["columns_removed"]:
                print(f"  - {c['name']} {c['type']}")
            for c in ch["columns_changed"]:
                print(f"  ~ {c['name']}: " + ", ".join(f"{k} {v['old']!r} -> {v['new']!r}" for k, v in c["diff"].items()))
        if diff["indexes_added"]:
            print("indexes added: " + ", ".join(diff["indexes_added"]))
        if diff["indexes_removed"]:
            print("indexes removed: " + ", ".join(diff["indexes_removed"]))
        if not has_diff:
            print("schemas match")
        if args.sql and lines:
            print("\n-- migration sketch")
            print("\n".join(lines))
    return 1 if has_diff else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
