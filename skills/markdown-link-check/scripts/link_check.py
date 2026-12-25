#!/usr/bin/env python3
"""Check local Markdown links, image paths and heading anchors offline.

Read-only, offline, Python standard library only.
Exit codes: 0 all local links resolve, 1 broken links, 2 usage/input error.
"""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
REF_RE = re.compile(r"^\s*\[[^\]]+\]:\s*<?(\S+?)>?\s*(?:\"[^\"]*\"\s*)?$", re.M)
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", re.M)
EXTERNAL = re.compile(r"^(?:https?://|mailto:|tel:|data:|javascript:)", re.I)


def slug(text):
    s = re.sub(r"`([^`]*)`", r"\1", text)
    s = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"[*_~]", "", s).strip().lower()
    s = re.sub(r"[^\w\s\u4e00-\u9fff-]", "", s)
    return re.sub(r"\s+", "-", s)


def anchors_of(path):
    if not path.is_file():
        return set()
    text = path.read_text(encoding="utf-8", errors="replace")
    return {slug(m.group(1)) for m in HEADING_RE.finditer(text)}


def check_file(md, root):
    text = md.read_text(encoding="utf-8", errors="replace")
    targets = [(m.group(1), "inline") for m in LINK_RE.finditer(text)]
    targets += [(m.group(1), "reference") for m in REF_RE.finditer(text)]
    broken = []
    checked = 0
    for raw, kind in targets:
        if EXTERNAL.match(raw):
            continue
        checked += 1
        url = unquote(raw.strip())
        if url.startswith("#"):
            dest, anchor = md, url[1:]
        elif "#" in url:
            file_part, anchor = url.split("#", 1)
            dest = (md.parent / file_part).resolve()
        else:
            dest, anchor = (md.parent / url).resolve(), None
        if not dest.exists():
            broken.append({"target": raw, "kind": kind, "reason": "missing file"})
            continue
        if anchor and dest.is_file() and dest.suffix.lower() == ".md":
            if slug(anchor) not in anchors_of(dest):
                broken.append({"target": raw, "kind": kind, "reason": "missing heading anchor"})
    return {"file": str(md), "checked": checked, "broken": broken}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path", nargs="?", default=".", help="Markdown file or directory")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    p = Path(args.path)
    if p.is_file():
        files = [p] if p.suffix.lower() == ".md" else []
    elif p.is_dir():
        files = sorted(p.rglob("*.md"))
    else:
        print(f"not found: {p}", file=sys.stderr)
        return 2
    if not files:
        print(f"no Markdown files under {p}", file=sys.stderr)
        return 2
    results = [check_file(f, p if p.is_dir() else p.parent) for f in files]
    total = sum(r["checked"] for r in results)
    broken = [dict(r, target=r["target"]) for r in results for r in r["broken"]]
    out = {"files": len(results), "links_checked": total, "broken_count": len(broken),
           "broken": broken, "results": results}
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"files={len(results)} links={total} broken={len(broken)}")
        for b in broken:
            print(f"  {Path(b['file']).name}: {b['target']} -> {b['reason']}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
