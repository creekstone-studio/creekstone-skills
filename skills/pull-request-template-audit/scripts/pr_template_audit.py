#!/usr/bin/env python3
"""Audit a pull request description against a team template.

Checks length, linked issue, change summary, test evidence, unchecked
boxes, draft markers and rollback notes. Reads a Markdown file offline
and prints findings or JSON. Exit 1 when anything is flagged.
"""
import argparse
import json
import re
import sys
from pathlib import Path

CHECKBOX_RE = re.compile(r"^\s*[-*]\s*\[([ xX])\]\s*(.+)$", re.M)
ISSUE_RE = re.compile(r"(?i)(?:fixes|closes|resolves|refs?|see)?\s*#\d+|\b[A-Z][A-Z0-9]+-\d+\b|https?://\S+/(?:issues|pull)/\d+")
HEADING_RE = re.compile(r"^#{1,4}\s*(.+?)\s*$", re.M)
WIP_RE = re.compile(r"(?i)\b(wip|do not merge|work in progress|dnm)\b|^draft\b")
TEST_WORDS = re.compile(r"(?i)\b(test|tested|testing|pytest|jest|manual check|verification|how to verify)\b")
SUMMARY_WORDS = re.compile(r"(?i)\b(summary|what changed|changes|overview|description|why)\b")
ROLLBACK_WORDS = re.compile(r"(?i)\b(rollback|revert plan|roll back|risk|flag off)\b")


def audit(text, title):
    body = text.strip()
    head = re.sub(r"<!--.*?-->", "", body, flags=re.S).strip()
    findings = []
    def add(rule, sev, msg):
        findings.append({"rule": rule, "severity": sev, "message": msg})
    if len(head) < 40:
        add("P001", "HIGH", f"description too short ({len(head)} chars after removing HTML comments)")
    if not ISSUE_RE.search(head + " " + title):
        add("P002", "MEDIUM", "no linked issue or ticket reference")
    boxes = CHECKBOX_RE.findall(head)
    unchecked = [t.strip() for mark, t in boxes if mark == " "]
    if unchecked:
        add("P003", "MEDIUM", f"{len(unchecked)} checklist item(s) left unchecked: " + "; ".join(unchecked[:3]))
    headings = [h.strip() for h in HEADING_RE.findall(head)]
    if not any(TEST_WORDS.search(h) for h in headings) and not re.search(r"(?im)^(?:[-*]\s*)?(?:tests?|tested|testing)\s*:", head):
        add("P004", "MEDIUM", "no test evidence section or 'Tests:' line")
    if WIP_RE.search(title or "") or WIP_RE.search(head):
        add("P005", "HIGH", "draft/WIP marker present")
    if not any(SUMMARY_WORDS.search(h) for h in headings) and len(headings) > 0:
        add("P006", "LOW", "no summary/what-changed section heading")
    if not ROLLBACK_WORDS.search(head):
        add("P007", "LOW", "no rollback or risk note")
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["rule"]))
    return findings, {"chars": len(head), "headings": headings, "checkboxes": len(boxes),
                      "unchecked": len(unchecked)}


def main():
    ap = argparse.ArgumentParser(description="Audit a pull request description file.")
    ap.add_argument("description", help="Markdown file with the PR description")
    ap.add_argument("--title", default="", help="PR title, checked for draft markers and issue refs")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        text = Path(a.description).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        print(f"error: cannot read {a.description}: {e}", file=sys.stderr)
        sys.exit(2)
    findings, meta = audit(text, a.title)
    if a.json:
        print(json.dumps({"summary": meta, "findings": findings}, indent=2))
    else:
        print(f"description: {meta['chars']} chars, {len(meta['headings'])} heading(s), "
              f"{meta['checkboxes']} checkbox(es), {len(findings)} finding(s)")
        for f in findings:
            print(f"[{f['rule']}] {f['severity']:<6} {f['message']}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
