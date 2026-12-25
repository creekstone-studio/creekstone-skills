#!/usr/bin/env python3
"""markdown-toc-check: validate heading hierarchy, duplicate anchors and an existing TOC block."""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

HEAD_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
TOC_START = "<!-- toc -->"
TOC_END = "<!-- /toc -->"
PUNCT = re.compile(r"[^\w\s-]", re.UNICODE)


def slugify(text):
    s = PUNCT.sub("", text.strip().lower())
    s = re.sub(r"\s+", "-", s)
    return s


def parse_headings(text):
    headings = []
    in_fence = False
    fence_char = None
    for lineno, line in enumerate(text.splitlines(), start=1):
        fm = re.match(r"^\s*(`{3,}|~{3,})", line)
        if fm:
            marker = fm.group(1)[0]
            if not in_fence:
                in_fence, fence_char = True, marker
            elif marker == fence_char:
                in_fence, fence_char = False, None
            continue
        if in_fence:
            continue
        m = HEAD_RE.match(line)
        if m:
            raw = m.group(2).strip()
            clean = re.sub(r"[*_`\[\]]", "", raw)
            headings.append({"line": lineno, "level": len(m.group(1)),
                             "text": raw, "anchor": slugify(clean)})
    return headings


def main():
    ap = argparse.ArgumentParser(description="Check Markdown headings and generate a GitHub-compatible TOC.")
    ap.add_argument("source", help="Markdown file path, or '-' for stdin")
    ap.add_argument("--print-toc", action="store_true", help="print the generated TOC to stdout")
    ap.add_argument("--min-level", type=int, default=2, help="minimum level included in TOC (default: 2)")
    ap.add_argument("--max-level", type=int, default=3, help="maximum level included in TOC (default: 3)")
    ap.add_argument("--json", action="store_true", help="emit structured JSON report")
    args = ap.parse_args()
    try:
        text = sys.stdin.read() if args.source == "-" else Path(args.source).read_text(encoding="utf-8")
        label = "<stdin>" if args.source == "-" else Path(args.source).name
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    headings = parse_headings(text)
    findings = []
    levels = [h["level"] for h in headings]
    if levels.count(1) > 1:
        findings.append(dict(code="T002", severity="MEDIUM", message=f"{levels.count(1)} H1 headings found"))
    if levels and levels[0] != 1:
        findings.append(dict(code="T003", severity="LOW", message="document does not start with an H1 heading"))
    prev = 0
    for h in headings:
        if prev and h["level"] > prev + 1:
            findings.append(dict(code="T001", severity="MEDIUM", line=h["line"],
                                 message=f"heading level jumps from H{prev} to H{h['level']}"))
        if not h["anchor"]:
            findings.append(dict(code="T005", severity="MEDIUM", line=h["line"], message="empty heading anchor"))
        prev = h["level"]

    counts = Counter(h["anchor"] for h in headings if h["anchor"])
    used = set()
    for h in headings:
        base = h["anchor"]
        if base in used and counts[base] > 1:
            n = sum(1 for x in headings[:headings.index(h)] if x["anchor"] == base)
            h["anchor"] = f"{base}-{n}"
        used.add(h["anchor"])
    for base, n in counts.items():
        if n > 1:
            findings.append(dict(code="T004", severity="MEDIUM",
                                 message=f"duplicate heading text generates {n} suffixed anchors for {base!r}"))

    toc_lines = [f"{'  ' * (h['level'] - args.min_level)}- [{h['text']}](#{h['anchor']})"
                 for h in headings if args.min_level <= h["level"] <= args.max_level]
    toc = "\n".join(toc_lines)
    if TOC_START in text and TOC_END in text:
        start = text.index(TOC_START) + len(TOC_START)
        end = text.index(TOC_END, start)
        existing = text[start:end].strip()
        if existing != toc:
            findings.append(dict(code="T006", severity="MEDIUM",
                                 message="existing <!-- toc --> block is out of sync with headings"))

    if args.json:
        print(json.dumps({"source": label, "headings": headings, "toc": toc,
                          "toc_lines": toc_lines, "findings": findings}, ensure_ascii=False, indent=2))
    else:
        if args.print_toc or not findings:
            print(toc if toc else "(no headings in selected level range)")
        for f in findings:
            print(f"[{f['code']}] {f.get('line', '-')}: {f['message']}", file=sys.stderr)
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())
