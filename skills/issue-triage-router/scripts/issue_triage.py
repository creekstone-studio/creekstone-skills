#!/usr/bin/env python3
"""Rule-based issue triage router with privacy redaction (offline, stdlib only)."""
import argparse
import json
import re
import sys
from pathlib import Path

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
TOKEN = re.compile(r"\b(?:ghp_|github_pat_|sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16})[A-Za-z0-9_-]*")
IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
PHONE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")

RULES = [
    ("security", r"\b(security|vulnerability|cve|exploit|auth bypass|xss|sqli|leak|credential|private key)\b", "security"),
    ("bug", r"\b(bug|crash|error|exception|broken|fails?|regression|panic|500|traceback)\b", "engineering"),
    ("performance", r"\b(slow|latency|performance|memory leak|oom|timeout|throughput)\b", "engineering"),
    ("build-ci", r"\b(build|ci|pipeline|workflow|github actions|deploy|docker|npm install|compile)\b", "devops"),
    ("docs", r"\b(docs?|documentation|readme|typo|spelling|translation)\b", "documentation"),
    ("feature", r"\b(feature|enhancement|request|support for|add ability|proposal)\b", "product"),
    ("question", r"\b(question|how do i|how to|why does|help wanted|clarify)\b", "support"),
]
URGENT = re.compile(r"\b(p0|critical|urgent|production|outage|data loss|security|blocked|blocker|crash)\b", re.I)
LOW = re.compile(r"\b(typo|cosmetic|nit|nice to have|question|documentation)\b", re.I)
REPRO = re.compile(r"\b(steps to reproduce|reproduce|repro|how to trigger)\b", re.I)
ENV = re.compile(r"\b(os|version|environment|browser|python|node|platform)\b", re.I)
EXPECTED = re.compile(r"\b(expected|actual|observed)\b", re.I)


def redact(text):
    text = TOKEN.sub("[REDACTED_TOKEN]", text)
    text = EMAIL.sub("[REDACTED_EMAIL]", text)
    text = PHONE.sub("[REDACTED_PHONE]", text)
    text = IPV4.sub("[REDACTED_IP]", text)
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", nargs="?", help="Issue text file, or '-' for stdin")
    ap.add_argument("--title", default="", help="Issue title")
    ap.add_argument("--body", default="", help="Issue body")
    ap.add_argument("--stdin", action="store_true", help="Read issue text from stdin")
    ap.add_argument("--json", action="store_true", help="Emit structured JSON report")
    args = ap.parse_args()
    if args.stdin or args.file == "-":
        text = sys.stdin.read()
    elif args.file:
        try:
            text = Path(args.file).read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
    else:
        text = (args.title + "\n" + args.body).strip()
    if not text.strip():
        print("error: empty issue text", file=sys.stderr)
        return 2
    raw = text
    text = redact(raw)
    low = text.lower()
    scores = [(name, len(re.findall(pat, low)), team) for name, pat, team in RULES]
    scores = [x for x in scores if x[1] > 0]
    category, team = (scores[0][0], scores[0][2]) if scores else ("uncategorized", "triage")
    if URGENT.search(low):
        priority = "P0" if re.search(r"\b(p0|outage|data loss|production|security)\b", low) else "P1"
    elif LOW.search(low):
        priority = "P3"
    else:
        priority = "P2"
    findings = []
    if not REPRO.search(low) and category in ("bug", "security", "performance"):
        findings.append(dict(code="T001", severity="MEDIUM", message="Missing reproduction steps"))
    if not ENV.search(low) and category in ("bug", "security", "performance"):
        findings.append(dict(code="T002", severity="LOW", message="Missing environment or version info"))
    if not EXPECTED.search(low) and category in ("bug", "feature"):
        findings.append(dict(code="T003", severity="LOW", message="Missing expected/actual behavior"))
    if raw != text:
        findings.append(dict(code="T004", severity="HIGH", message="Potential PII or secret redacted from text"))
    labels = [category, priority]
    if team != "triage":
        labels.append("team:" + team)
    checklist = ["Confirm the issue is not a duplicate",
                 "Verify the reported version and environment",
                 "Assign an owner and target milestone"]
    if priority in ("P0", "P1"):
        checklist.insert(0, "Escalate to on-call / security owner immediately")
    report = dict(category=category, priority=priority, route=team, labels=labels,
                  redacted=(raw != text), findings=findings, checklist=checklist,
                  sanitized_text=text[:4000])
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Triage: {priority} | {category} | route={team} | labels={', '.join(labels)}")
        for f in findings:
            print(f"  [{f['severity']}] {f['code']}: {f['message']}")
        print("Checklist:")
        for c in checklist:
            print(f"  - {c}")
    return 1 if priority in ("P0", "P1") or findings else 0


if __name__ == "__main__":
    sys.exit(main())
