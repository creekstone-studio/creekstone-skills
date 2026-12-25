#!/usr/bin/env python3
"""html-meta-audit: offline HTML metadata, accessibility and SEO baseline audit."""
import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path


class Auditor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.title = ""
        self.in_title = False
        self.metas = {}
        self.dup_ids = []
        self.ids = set()
        self.imgs = 0
        self.imgs_no_alt = 0
        self.h1 = 0
        self.empty_links = 0
        self.inline_scripts = 0
        self.findings = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "title":
            self.in_title = True
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.metas.setdefault(key, []).append(a.get("content", ""))
        elif tag == "img":
            self.imgs += 1
            if "alt" not in a:
                self.imgs_no_alt += 1
        elif tag == "h1":
            self.h1 += 1
        elif tag == "a":
            href = (a.get("href") or "").strip()
            if not href or href == "#":
                self.empty_links += 1
        elif tag == "script":
            if not a.get("src") and not a.get("type", "").startswith("application/"):
                self.inline_scripts += 1
        if "id" in a:
            if a["id"] in self.ids:
                self.dup_ids.append(a["id"])
            else:
                self.ids.add(a["id"])

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def audit(text, name):
    p = Auditor()
    p.feed(text)
    p.close()
    f = p.findings
    add = lambda c, s, m: f.append(dict(code=c, severity=s, file=name, message=m))
    if not p.lang:
        add("M001", "LOW", "missing <html lang> attribute")
    title = p.title.strip()
    if not title:
        add("M002", "MEDIUM", "missing or empty <title>")
    elif len(title) > 70:
        add("M003", "LOW", f"title too long ({len(title)} chars, recommended <=70)")
    desc = " ".join(p.metas.get("description", [])).strip()
    if not desc:
        add("M004", "MEDIUM", "missing <meta name=description>")
    elif len(desc) < 50:
        add("M005", "LOW", f"meta description short ({len(desc)} chars)")
    if "viewport" not in p.metas:
        add("M006", "MEDIUM", "missing <meta name=viewport>")
    if p.imgs_no_alt:
        add("M007", "MEDIUM", f"{p.imgs_no_alt}/{p.imgs} <img> elements have no alt attribute")
    if p.h1 == 0:
        add("M008", "LOW", "no <h1> heading found")
    elif p.h1 > 1:
        add("M009", "LOW", f"{p.h1} <h1> headings found; consider one per page")
    if p.empty_links:
        add("M010", "LOW", f"{p.empty_links} empty or '#' links")
    if p.dup_ids:
        add("M011", "HIGH", "duplicate id attributes: " + ", ".join(sorted(set(p.dup_ids))[:5]))
    og = [k for k in ("og:title", "og:description", "og:image", "og:url") if k not in p.metas]
    if og:
        add("M012", "LOW", "missing Open Graph tags: " + ", ".join(og))
    return dict(file=name, title=title, lang=p.lang, images=p.imgs, h1=p.h1,
                metas=sorted(p.metas), findings=f), f


def main():
    ap = argparse.ArgumentParser(description="Audit HTML metadata and accessibility basics")
    ap.add_argument("paths", nargs="+", help="HTML files or directories")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    files = []
    for p in args.paths:
        q = Path(p)
        if q.is_dir():
            files.extend(sorted(x for x in q.rglob("*") if x.is_file() and x.suffix.lower() in (".html", ".htm")))
        elif q.is_file():
            files.append(q)
        else:
            print(f"file not found: {p}", file=sys.stderr)
            return 2
    reports, findings = [], []
    for f in files:
        try:
            r, fs = audit(f.read_text(encoding="utf-8", errors="replace"), str(f))
        except OSError as e:
            print(f"read error: {e}", file=sys.stderr)
            return 2
        reports.append(r)
        findings.extend(fs)
    out = dict(files=len(files), reports=reports, findings=findings)
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"files={out['files']} findings={len(findings)}")
        for x in findings:
            print(f"  [{x['severity']}] {x['code']} {x['file']} {x['message']}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
