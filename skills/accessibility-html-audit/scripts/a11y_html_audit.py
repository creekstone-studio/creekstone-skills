#!/usr/bin/env python3
"""Static accessibility audit for HTML files using html.parser.

Flags img without alt, unlabeled form controls, missing lang, heading
level skips, empty links and buttons, duplicate ids and focusable
elements hidden with aria-hidden. Offline, read-only, standard library.
"""
import argparse
import json
import sys
from html.parser import HTMLParser
from pathlib import Path

RULES = {
    "A001": ("MEDIUM", "html element has no lang attribute"),
    "A002": ("HIGH", "img element has no alt attribute"),
    "A003": ("MEDIUM", "form control has no label, aria-label or aria-labelledby"),
    "A004": ("MEDIUM", "link has no usable href"),
    "A005": ("MEDIUM", "link or button has no accessible text"),
    "A007": ("LOW", "heading level skipped"),
    "A008": ("LOW", "page has no h1"),
    "A009": ("LOW", "page has more than one h1"),
    "A010": ("MEDIUM", "duplicate id attribute"),
    "A011": ("HIGH", "focusable element inside aria-hidden=true"),
}
FOCUSABLE = {"a", "button", "input", "select", "textarea"}
SKIP_INPUT_TYPES = {"hidden", "submit", "button", "reset", "image"}


VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param",
        "source", "track", "wbr"}


class Audit(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.findings = []
        self.ids = {}
        self.label_for = set()
        self.inputs = []
        self.label_depth = 0
        self.aria_stack = []
        self.hidden = False
        self.text_stack = []
        self.headings = []
        self.has_lang = False
        self.seen_html = False

    def add(self, rule, line, detail):
        self.findings.append({"rule": rule, "line": line, "detail": detail})

    def handle_starttag(self, tag, attrs):
        line = self.getpos()[0]
        ad = {k.lower(): (v if v is not None else "") for k, v in attrs}
        hidden_parent = self.hidden
        if tag == "html":
            self.seen_html = True
            self.has_lang = bool(ad.get("lang", "").strip())
        if tag == "label":
            self.label_depth += 1
            if ad.get("for"):
                self.label_for.add(ad["for"])
        if ad.get("id"):
            if ad["id"] in self.ids:
                self.add("A010", line, f'id="{ad["id"]}" first used on line {self.ids[ad["id"]]}')
            else:
                self.ids[ad["id"]] = line
        if tag == "img" and "alt" not in ad:
            self.add("A002", line, f'<img src="{ad.get("src", "?")}">')
        if tag == "input" and ad.get("type", "text").lower() not in SKIP_INPUT_TYPES:
            self.inputs.append((line, ad, self.label_depth > 0))
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings.append((int(tag[1]), line))
        if tag == "a" and not ad.get("href", "").strip():
            self.add("A004", line, "anchor without href")
        is_input_hidden = tag == "input" and ad.get("type", "text").lower() == "hidden"
        focusable = (tag in FOCUSABLE and not is_input_hidden) or (tag == "a" and "href" in ad)
        if "tabindex" in ad and ad["tabindex"].lstrip("-").isdigit() and int(ad["tabindex"]) >= 0:
            focusable = True
        if hidden_parent and focusable:
            self.add("A011", line, f"<{tag}> inside aria-hidden=true")
        if tag in ("a", "button"):
            self.text_stack.append({"tag": tag, "line": line,
                                    "label": bool(ad.get("aria-label") or ad.get("aria-labelledby") or ad.get("title")),
                                    "text": ""})
        if tag not in VOID:
            self.aria_stack.append(self.hidden)
            self.hidden = hidden_parent or ad.get("aria-hidden", "").lower() == "true"

    def handle_endtag(self, tag):
        if tag in ("a", "button") and self.text_stack:
            top = self.text_stack.pop()
            if top["tag"] == tag and not top["text"].strip() and not top["label"]:
                self.add("A005", top["line"], f"empty <{tag}>")
        if tag == "label" and self.label_depth > 0:
            self.label_depth -= 1
        if tag not in VOID and self.aria_stack:
            self.hidden = self.aria_stack.pop()

    def handle_data(self, data):
        if self.text_stack:
            self.text_stack[-1]["text"] += data


def audit_html(text):
    p = Audit()
    p.feed(text)
    p.close()
    if p.seen_html and not p.has_lang:
        p.add("A001", 1, "<html> without lang")
    for line, ad, in_label in p.inputs:
        ok = in_label or ad.get("aria-label") or ad.get("aria-labelledby") or ad.get("title")
        if not ok and ad.get("id") and ad["id"] in p.label_for:
            ok = True
        if not ok:
            p.add("A003", line, f'<input type="{ad.get("type", "text")}" name="{ad.get("name", "?")}">')
    h1s = [l for lv, l in p.headings if lv == 1]
    if not h1s:
        p.add("A008", 1, "no h1 on the page")
    elif len(h1s) > 1:
        p.add("A009", h1s[1], f"{len(h1s)} h1 elements")
    prev = None
    for lv, line in p.headings:
        if prev is not None and lv > prev + 1:
            p.add("A007", line, f"h{prev} -> h{lv}")
        prev = lv
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    for f in p.findings:
        f["severity"] = RULES[f["rule"]][0]
        f["message"] = RULES[f["rule"]][1]
    p.findings.sort(key=lambda f: (order[f["severity"]], f["line"]))
    return p.findings


def main():
    ap = argparse.ArgumentParser(description="Static accessibility audit for HTML files.")
    ap.add_argument("files", nargs="+", help="HTML files to audit")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    all_findings, per_file = [], {}
    for fp in a.files:
        try:
            text = Path(fp).read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            print(f"error: cannot read {fp}: {e}", file=sys.stderr)
            sys.exit(2)
        fs = audit_html(text)
        per_file[fp] = len(fs)
        for f in fs:
            f["file"] = fp
            all_findings.append(f)
    if a.json:
        print(json.dumps({"files": per_file, "findings": all_findings}, indent=2))
    else:
        print(f"files: {len(per_file)}  findings: {len(all_findings)}")
        for f in all_findings:
            print(f"[{f['rule']}] {f['severity']:<6} {f['file']}:{f['line']} {f['message']} ({f['detail']})")
    sys.exit(1 if all_findings else 0)


if __name__ == "__main__":
    main()
