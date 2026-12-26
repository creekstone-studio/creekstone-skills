#!/usr/bin/env python3
"""Diff two BIND-style DNS zone files and flag record-level problems.

Usage:
  python3 zone_diff.py old.zone new.zone [--json]
Exit codes: 0 = zones match and no issues, 1 = differences or zone issues, 2 = input error.
Supports $ORIGIN, $TTL, @, relative names, comments (; ...) and multi-line ( ... ) records.
"""
import argparse
import json
import re
import sys
from collections import defaultdict

TYPE_RE = re.compile(r"^(?:IN\s+)?(SOA|NS|A|AAAA|CNAME|MX|TXT|PTR|SRV|CAA|TXT|SPF|DS|DNSKEY|NAPTR|TLSA)\b", re.I)
TTL_RE = re.compile(r"^(\d+[smhdw]?)$", re.I)


def to_seconds(t):
    m = re.fullmatch(r"(\d+)([smhdw]?)", t.lower())
    if not m:
        return None
    n, u = int(m.group(1)), m.group(2)
    return n * {"": 1, "s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800}[u]


def absolute(name, origin):
    if name == "@":
        return origin
    if name.endswith("."):
        return name[:-1].lower()
    return (name + "." + origin if origin else name).lower().rstrip(".")


def parse_zone(path):
    try:
        text = open(path, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as e:
        raise ValueError(str(e))
    text = re.sub(r"\(([^)]*)\)", lambda m: m.group(1).replace("\n", " "), text)
    origin, default_ttl, last_name = "", None, ""
    records, errors = [], []
    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.split(";", 1)[0].strip()
        if not line:
            continue
        if line.upper().startswith("$ORIGIN"):
            origin = line.split(None, 1)[1].strip().rstrip(".").lower()
            continue
        if line.upper().startswith("$TTL"):
            tok = line.split(None, 1)[1].strip()
            default_ttl = to_seconds(tok)
            continue
        if line.startswith("$"):
            continue
        tokens = line.split()
        if raw[:1].isspace() and last_name:
            name = last_name
        else:
            name = absolute(tokens[0], origin)
            tokens = tokens[1:]
        last_name = name
        ttl = default_ttl
        if tokens and TTL_RE.fullmatch(tokens[0]) and not TYPE_RE.match(" ".join(tokens[:2])):
            ttl = to_seconds(tokens[0])
            tokens = tokens[1:]
        if tokens and tokens[0].upper() == "IN":
            tokens = tokens[1:]
        if not tokens:
            errors.append({"line": lineno, "error": "missing record type"})
            continue
        rtype = tokens[0].upper()
        rdata = " ".join(tokens[1:]).strip()
        if not rdata:
            errors.append({"line": lineno, "name": name, "error": "missing rdata"})
            continue
        if rtype in ("CNAME", "NS", "PTR", "MX", "SRV"):
            parts = rdata.split()
            if rtype == "MX" and len(parts) >= 2:
                parts[-1] = absolute(parts[-1], origin)
            elif rtype in ("NS", "CNAME", "PTR") and parts:
                parts[-1] = absolute(parts[-1], origin)
            elif rtype == "SRV" and len(parts) >= 4:
                parts[-1] = absolute(parts[-1], origin)
            rdata = " ".join(parts)
        elif rtype in ("A", "AAAA", "TXT"):
            rdata = rdata if rtype == "TXT" else rdata.lower()
        records.append({"name": name, "type": rtype, "ttl": ttl, "rdata": rdata, "line": lineno})
    return records, errors


def issues_of(records):
    out = []
    by_name = defaultdict(list)
    has_soa = has_ns = False
    for r in records:
        by_name[r["name"]].append(r)
        has_soa |= r["type"] == "SOA"
        has_ns |= r["type"] == "NS"
    if not has_soa:
        out.append({"code": "MISSING_SOA", "name": "", "detail": "zone has no SOA record"})
    if not has_ns:
        out.append({"code": "MISSING_NS", "name": "", "detail": "zone has no NS record"})
    for name, rs in sorted(by_name.items()):
        cnames = [r for r in rs if r["type"] == "CNAME"]
        if len(cnames) > 1:
            out.append({"code": "MULTIPLE_CNAME", "name": name, "detail": f"{len(cnames)} CNAME records at one name"})
        if cnames and any(r["type"] != "CNAME" for r in rs):
            out.append({"code": "CNAME_CONFLICT", "name": name, "detail": "CNAME coexists with other record types"})
        if cnames and any(r["type"] in ("A", "AAAA", "TXT") for r in rs) is False and len(cnames) == 1:
            pass
        for r in rs:
            if r["ttl"] is not None and r["ttl"] < 60:
                out.append({"code": "LOW_TTL", "name": name, "detail": f"{r['type']} TTL {r['ttl']}s is below 60s"})
    return out


def key(r):
    return (r["name"], r["type"], r["rdata"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("old_zone")
    ap.add_argument("new_zone")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        old_recs, old_err = parse_zone(a.old_zone)
        new_recs, new_err = parse_zone(a.new_zone)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if old_err or new_err:
        print(f"error: parse errors old={len(old_err)} new={len(new_err)}", file=sys.stderr)
        for e in old_err[:5]:
            print(f"  old line {e['line']}: {e['error']}", file=sys.stderr)
        for e in new_err[:5]:
            print(f"  new line {e['line']}: {e['error']}", file=sys.stderr)
        return 2

    old_map = {key(r): r for r in old_recs}
    new_map = {key(r): r for r in new_recs}
    added = sorted((k for k in set(new_map) - set(old_map)))
    removed = sorted((k for k in set(old_map) - set(new_map)))
    reordered = sorted(k for k in set(old_map) & set(new_map) if old_map[k]["ttl"] != new_map[k]["ttl"])
    issues = issues_of(new_recs)
    ttl_changes = [{"name": k[0], "type": k[1], "rdata": k[2],
                    "old_ttl": old_map[k]["ttl"], "new_ttl": new_map[k]["ttl"]} for k in reordered]
    changed = bool(added or removed or ttl_changes)
    flagged = changed or bool(issues)
    result = {"old_records": len(old_recs), "new_records": len(new_recs),
              "added": [list(x) for x in added], "removed": [list(x) for x in removed],
              "ttl_changes": ttl_changes, "issues": issues, "flagged": flagged}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"records {len(old_recs)} -> {len(new_recs)}: +{len(added)} -{len(removed)} ttl_changes {len(ttl_changes)}")
        for x in added:
            print(f"+ {x[0]} {x[1]} {x[2]}")
        for x in removed:
            print(f"- {x[0]} {x[1]} {x[2]}")
        for t in ttl_changes:
            print(f"~ {t['name']} {t['type']} {t['rdata']}: TTL {t['old_ttl']} -> {t['new_ttl']}")
        for i in issues:
            print(f"ISSUE {i['code']} {i['name']}: {i['detail']}")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
