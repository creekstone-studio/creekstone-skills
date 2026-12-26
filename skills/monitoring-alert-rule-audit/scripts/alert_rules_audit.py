#!/usr/bin/env python3
"""Audit Prometheus-style alert rules for hygiene gaps.

Parses a rules YAML file line by line (no PyYAML dependency) and checks
each alert for an expr, a `for:` duration, a valid severity label, a
summary or description annotation, a runbook link and duplicate names.
Offline and read-only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

VALID_SEVERITY = {"critical", "warning", "info"}
RULES = {
    "A001": ("MEDIUM", "alert has no for duration (fires on a single scrape)"),
    "A002": ("MEDIUM", "alert has no severity label"),
    "A003": ("LOW", "severity is outside critical/warning/info"),
    "A004": ("LOW", "alert has neither summary nor description annotation"),
    "A005": ("LOW", "alert has no runbook_url annotation"),
    "A006": ("HIGH", "duplicate alert name"),
    "A007": ("MEDIUM", "expr contains no metric identifier (constant expression)"),
    "A008": ("HIGH", "alert has no expr"),
}


def parse(text):
    rules, cur = [], None
    for i, raw in enumerate(text.splitlines(), 1):
        line = raw.split(" #", 1)[0].rstrip()
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        m = re.match(r"^-?\s*alert:\s*(.+)$", s)
        if m:
            cur = {"name": m.group(1).strip().strip("'\""), "line": i, "expr": None, "for": None,
                   "severity": None, "summary": None, "description": None, "runbook_url": None,
                   "group": None}
            rules.append(cur)
            continue
        if cur is None:
            continue
        for key in ("expr", "for", "severity", "summary", "description", "runbook_url"):
            km = re.match(rf"^{key}:\s*(.*)$", s)
            if km and cur[key] is None:
                val = km.group(1).strip().strip("'\"")
                if key == "runbook_url" or key == "summary" or key == "description":
                    cur[key] = val
                else:
                    cur[key] = val
                break
    return rules


def is_constant(expr):
    e = re.sub(r'"[^"]*"|\'[^\']*\'', "", expr)
    e = re.sub(r"[a-zA-Z_][a-zA-Z0-9_]*\s*\(", "(", e)
    ids = re.findall(r"[a-zA-Z_][a-zA-Z0-9_]*", e)
    keywords = {"and", "or", "unless", "by", "without", "on", "ignoring", "group_left", "group_right",
                "bool", "offset", "inf", "nan"}
    return not [x for x in ids if x.lower() not in keywords]


def audit(rules):
    findings, seen = [], {}
    def add(rule, target, detail=""):
        sev, msg = RULES[rule]
        findings.append({"rule": rule, "severity": sev, "target": target, "message": msg,
                         "detail": detail} if detail else {"rule": rule, "severity": sev, "target": target, "message": msg})
    for r in rules:
        name = r["name"]
        tgt = f"{name} (line {r['line']})"
        if name in seen:
            add("A006", tgt, f"first defined on line {seen[name]}")
        else:
            seen[name] = r["line"]
        if not r["expr"]:
            add("A008", tgt)
        elif is_constant(r["expr"]):
            add("A007", tgt, r["expr"][:80])
        if not r["for"]:
            add("A001", tgt)
        if not r["severity"]:
            add("A002", tgt)
        elif r["severity"].lower() not in VALID_SEVERITY:
            add("A003", tgt, r["severity"])
        if not r["summary"] and not r["description"]:
            add("A004", tgt)
        if not r["runbook_url"]:
            add("A005", tgt)
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["target"], f["rule"]))
    return findings


def main():
    ap = argparse.ArgumentParser(description="Audit alert rules for missing fields and duplicates.")
    ap.add_argument("rules", help="YAML file with alert rules")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        text = Path(a.rules).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        print(f"error: cannot read {a.rules}: {e}", file=sys.stderr)
        sys.exit(2)
    rules = parse(text)
    if not rules:
        print("error: no 'alert:' entries found", file=sys.stderr)
        sys.exit(2)
    findings = audit(rules)
    if a.json:
        print(json.dumps({"alerts": len(rules), "findings": findings}, indent=2))
    else:
        print(f"alerts: {len(rules)}  findings: {len(findings)}")
        for f in findings:
            extra = f" ({f['detail']})" if f.get("detail") else ""
            print(f"[{f['rule']}] {f['severity']:<6} {f['target']}: {f['message']}{extra}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
