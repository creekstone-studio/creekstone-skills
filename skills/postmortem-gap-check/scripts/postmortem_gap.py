#!/usr/bin/env python3
"""Check an incident postmortem document for required sections and owners.

Reads a Markdown postmortem and checks for impact, timeline, root cause,
action items, detection and prevention sections, whether every action
item has an owner and a due date, and whether the timeline has at least
three entries. Offline, read-only, Python standard library only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HEADING = re.compile(r"^(#{1,4})\s+(.+?)\s*$")
BULLET_OR_NUM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
OWNER_RE = re.compile(r"@[\w-]+|\bowner\s*[:=\-]|\bassignee\s*[:=\-]|负责")
DUE_RE = re.compile(r"\b(?:due|deadline|by)\s*[:=\-]?\s*(?:\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}|[A-Z][a-z]{2,8}\s+\d{1,2})|(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)", re.I)
SECTIONS = [
    ("summary", "M001", "LOW", "no summary or overview section", ("summary", "overview", "abstract", "摘要", "tl;dr")),
    ("impact", "M002", "HIGH", "no impact section", ("impact", "影响", "severity", "customer impact")),
    ("timeline", "M003", "HIGH", "no timeline section", ("timeline", "chronology", "sequence of events", "时间线")),
    ("root_cause", "M004", "HIGH", "no root cause section", ("root cause", "root-cause", "cause", "根因", "why")),
    ("action_items", "M005", "HIGH", "no action items section", ("action item", "action-item", "follow-up", "follow up", "remediation", "整改", "行动", "todo")),
    ("detection", "M006", "MEDIUM", "no detection or monitoring section", ("detection", "monitor", "alert", "how we found", "检测", "发现")),
    ("prevention", "M007", "LOW", "no prevention or lessons section", ("prevent", "lesson", "预防", "lessons learned")),
]
RULES = {
    "M008": ("MEDIUM", "action item has no owner"),
    "M009": ("MEDIUM", "action item has no due date"),
    "M010": ("HIGH", "action items section lists no items"),
    "M011": ("LOW", "timeline has fewer than 3 entries"),
}


def parse_sections(lines):
    heads = []
    for i, l in enumerate(lines):
        m = HEADING.match(l)
        if m:
            heads.append({"level": len(m.group(1)), "title": m.group(2).strip(), "line": i, "key": None})
    for idx, h in enumerate(heads):
        end = len(lines)
        for nxt in heads[idx + 1:]:
            if nxt["level"] <= h["level"]:
                end = nxt["line"]
                break
        h["body"] = lines[h["line"] + 1:end]
    return heads


def match_sections(heads):
    found = {}
    for key, rule, sev, msg, words in SECTIONS:
        for h in heads:
            t = h["title"].lower()
            if any(w in t for w in words):
                found[key] = h
                h["key"] = key
                break
    return found


def audit(text):
    lines = text.splitlines()
    heads = parse_sections(lines)
    found = match_sections(heads)
    findings = []
    def add(rule, sev, msg, detail=""):
        item = {"rule": rule, "severity": sev, "message": msg}
        if detail:
            item["detail"] = detail
        findings.append(item)
    for key, rule, sev, msg, words in SECTIONS:
        if key not in found:
            add(rule, sev, msg)
    actions = []
    if "action_items" in found:
        for l in found["action_items"]["body"]:
            if BULLET_OR_NUM.match(l) and l.strip():
                actions.append(l.strip())
        if not actions:
            add("M010", "HIGH", RULES["M010"][1], "heading found but no bullet items")
    else:
        add("M010", "HIGH", RULES["M010"][1], "no action section to read from")
    for a in actions:
        if not OWNER_RE.search(a):
            add("M008", "MEDIUM", RULES["M008"][1], a[:110])
        if not DUE_RE.search(a):
            add("M009", "MEDIUM", RULES["M009"][1], a[:110])
    timeline_entries = 0
    if "timeline" in found:
        for l in found["timeline"]["body"]:
            if BULLET_OR_NUM.match(l) or re.search(r"\b\d{1,2}:\d{2}\b", l):
                timeline_entries += 1
        if timeline_entries < 3:
            add("M011", "LOW", RULES["M011"][1], f"{timeline_entries} entries")
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["rule"]))
    meta = {"sections_found": sorted(found), "sections_missing": [k for k, *_ in SECTIONS if k not in found],
            "action_items": len(actions), "timeline_entries": timeline_entries,
            "headings": [h["title"] for h in heads]}
    return findings, meta


def main():
    ap = argparse.ArgumentParser(description="Check a postmortem for missing sections and unowned actions.")
    ap.add_argument("document", help="Markdown postmortem file")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        text = Path(a.document).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        print(f"error: cannot read {a.document}: {e}", file=sys.stderr)
        sys.exit(2)
    if not text.strip():
        print("error: document is empty", file=sys.stderr)
        sys.exit(2)
    findings, meta = audit(text)
    if a.json:
        print(json.dumps({"summary": meta, "findings": findings}, indent=2))
    else:
        print(f"sections: {len(meta['sections_found'])}/7  actions: {meta['action_items']}  findings: {len(findings)}")
        for f in findings:
            extra = f" ({f['detail']})" if f.get("detail") else ""
            print(f"[{f['rule']}] {f['severity']:<6} {f['message']}{extra}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
