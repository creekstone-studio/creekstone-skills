#!/usr/bin/env python3
"""Static HTML accessibility audit using only Python's html.parser (offline)."""
import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
LOW_CONTRAST = re.compile(r"#(?:ccc|ddd|eee|fff|999|aaa|b0b0b0|cccccc)\b", re.I)


class Audit(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.findings = []
        self.counts = dict(elements=0, headings=[], images=0, form_controls=0, links=0, buttons=0, tables=0)
        self.stack = []
        self.ids = set()
        self.labels_for = set()
        self.in_title = False
        self.has_title = False
        self.lang = None
        self.heading_seq = []

    def add(self, code, severity, message, line):
        self.findings.append(dict(code=code, severity=severity, message=message, line=line))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        line = self.getpos()[0]
        self.counts["elements"] += 1
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "title":
            self.in_title = True
            self.has_title = True
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "label" and a.get("for"):
            self.labels_for.add(a["for"])
        if tag == "img":
            self.counts["images"] += 1
            alt = a.get("alt")
            if alt is None:
                self.add("A001", "HIGH", "Image has no alt attribute", line)
            elif not alt.strip() and a.get("role") != "presentation":
                self.add("A001", "LOW", "Image has an empty alt attribute", line)
        if tag in ("input", "select", "textarea"):
            self.counts["form_controls"] += 1
            if not (tag == "input" and a.get("type") in ("hidden", "submit", "button", "reset")):
                if not (a.get("aria-label") or a.get("aria-labelledby") or a.get("title")
                        or (a.get("id") and a["id"] in self.labels_for)):
                    self.add("A002", "MEDIUM", f"{tag} control has no associated label", line)
        if re.fullmatch(r"h[1-6]", tag):
            lvl = int(tag[1])
            self.counts["headings"].append(lvl)
            self.heading_seq.append((lvl, line))
        if tag == "a":
            self.counts["links"] += 1
        elif tag == "button":
            self.counts["buttons"] += 1
        elif tag == "table":
            self.counts["tables"] += 1
        if a.get("style") and LOW_CONTRAST.search(a["style"]):
            self.add("A007", "LOW", "Inline color may have insufficient contrast", line)
        if tag not in VOID:
            self.stack.append(dict(tag=tag, line=line, aria=bool(a.get("aria-label") or a.get("title")), text=""))

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]["tag"] == tag:
                frame = self.stack[i]
                self.stack = self.stack[:i]
                if tag in ("a", "button", "table") and not frame["text"].strip() and not frame["aria"]:
                    code, sev = {"a": ("A004", "MEDIUM"), "button": ("A005", "HIGH"),
                                 "table": ("A008", "LOW")}[tag]
                    self.add(code, sev, f"{tag} has no accessible text or aria-label", frame["line"])
                return
        # Unmatched closing tag: ignore stray markup

    def handle_data(self, data):
        if self.in_title and data.strip():
            self.has_title = True
        if self.stack:
            self.stack[-1]["text"] += data


def audit_html(text):
    p = Audit()
    p.feed(text)
    p.close()
    hs = p.counts["headings"]
    if 1 not in hs:
        p.add("A003", "MEDIUM", "Page has no h1 heading", 1)
    if hs.count(1) > 1:
        p.add("A003", "MEDIUM", f"Page has {hs.count(1)} h1 headings", 1)
    prev = 0
    for lvl, line in p.heading_seq:
        if prev and lvl > prev + 1:
            p.add("A003", "MEDIUM", f"Heading level jumps from h{prev} to h{lvl}", line)
        prev = lvl
    if not p.lang:
        p.add("A006", "LOW", "html element has no lang attribute", 1)
    if not p.has_title:
        p.add("A009", "LOW", "Page has no non-empty title", 1)
    sev_score = {"HIGH": 4, "MEDIUM": 2, "LOW": 1}
    score = max(0, 100 - sum(sev_score.get(f["severity"], 0) for f in p.findings))
    return dict(counts=p.counts, findings=p.findings, score=score,
                checklist=["Provide meaningful alt text for informative images",
                           "Associate every form control with a label",
                           "Keep a single h1 and avoid skipping heading levels"])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", nargs="?", help="HTML file, or '-' for stdin")
    ap.add_argument("--stdin", action="store_true", help="Read HTML from stdin")
    ap.add_argument("--root", help="Audit all .html/.htm files under a directory")
    ap.add_argument("--json", action="store_true", help="Emit structured JSON report")
    args = ap.parse_args()
    files = []
    if args.root:
        root = Path(args.root).resolve()
        if not root.is_dir():
            print(f"error: not a directory: {root}", file=sys.stderr)
            return 2
        files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in (".html", ".htm"))
        if not files:
            print("error: no HTML files found", file=sys.stderr)
            return 2
    elif args.stdin or args.file == "-":
        files = ["-"]
    elif args.file:
        files = [Path(args.file)]
    else:
        print("error: provide an HTML file, '-', --stdin or --root", file=sys.stderr)
        return 2
    results = {}
    for f in files:
        try:
            text = sys.stdin.read() if f == "-" else Path(f).read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        results[str(f)] = audit_html(text)
    all_findings = sum(len(r["findings"]) for r in results.values())
    report = dict(files=len(results), total_findings=all_findings,
                  min_score=min(r["score"] for r in results.values()),
                  results=results, checklist=next(iter(results.values()))["checklist"])
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"A11y static audit: {len(results)} file(s), {all_findings} finding(s), min score {report['min_score']}")
        for name, r in results.items():
            for x in r["findings"][:20]:
                print(f"  [{x['severity']}] {x['code']} {name}:{x['line']}: {x['message']}")
    return 1 if all_findings else 0


if __name__ == "__main__":
    sys.exit(main())
