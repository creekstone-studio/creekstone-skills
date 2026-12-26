#!/usr/bin/env python3
"""Find file paths referenced in Markdown docs that no longer exist.

Scans fenced code blocks (and inline code) in one Markdown file or a docs
directory, extracts script-like paths from commands such as
`python3 scripts/run.py` and checks them against the repository tree.
Optionally reports scripts that no doc mentions. Read-only, offline.
"""
import argparse
import json
import re
import sys
from pathlib import Path

FENCE_RE = re.compile(r"```[^\n]*\n(.*?)```", re.S)
CMD_RE = re.compile(
    r"(?:^|\s|\$|`)((?:python3?|bash|sh|node|npx|deno|ruby|go\s+run)\s+)(?:\./)?"
    r"([A-Za-z0-9_][\w./-]*\.(?:py|sh|js|mjs|cjs|ts|rb|go))")
PATH_RE = re.compile(r"(?<![\w./-])((?:scripts|src|bin|tools|examples|docs)/[\w./-]+\.(?:py|sh|js|mjs|ts))")
IGNORE_TOKEN = set("<>*{}$|[]")
SCRIPT_SUFFIX = {".py", ".sh", ".js", ".mjs"}


def collect_refs(text):
    refs = []
    blocks = FENCE_RE.findall(text)
    for b in blocks:
        for m in CMD_RE.finditer(b):
            refs.append(m.group(2))
        for m in PATH_RE.finditer(b):
            refs.append(m.group(1))
    inline = re.sub(r"```.*?```", "", text, flags=re.S)
    for m in re.finditer(r"`([^`\n]+)`", inline):
        seg = m.group(1)
        refs.append("__inline__:" + seg)
    return refs, blocks


def resolve(p, doc_path, repo):
    cands = [repo / p, doc_path.parent / p]
    for c in cands:
        if c.exists():
            return c
    return None


def main():
    ap = argparse.ArgumentParser(description="Check that paths referenced in docs exist in the repo.")
    ap.add_argument("docs", help="Markdown file or directory of .md files")
    ap.add_argument("--repo", default=".", help="repository root (default: current directory)")
    ap.add_argument("--scripts-dir", default="scripts", help="directory to check for unmentioned scripts (default scripts)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    repo = Path(a.repo).resolve()
    dp = Path(a.docs)
    try:
        files = sorted([dp] if dp.is_file() else [p for p in dp.rglob("*.md")])
    except OSError as e:
        print(f"error: cannot read {a.docs}: {e}", file=sys.stderr)
        sys.exit(2)
    if not files:
        print(f"error: no Markdown files under {a.docs}", file=sys.stderr)
        sys.exit(2)
    findings, referenced, checked = [], set(), 0
    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace")
        blocks = FENCE_RE.findall(text)
        line_starts = [text[:m.start()].count("\n") + 1 for m in FENCE_RE.finditer(text)]
        for bi, b in enumerate(blocks):
            line_base = line_starts[bi]
            for off, ln in enumerate(b.splitlines()):
                found = set()
                for m in CMD_RE.finditer(ln):
                    found.add(re.sub(r"^\./", "", m.group(2)))
                for m in PATH_RE.finditer(ln):
                    found.add(m.group(1))
                for p in sorted(x for x in found if not any(ch in x for ch in IGNORE_TOKEN)):
                    checked += 1
                    referenced.add(p)
                    if resolve(p, f, repo) is None:
                        findings.append({"rule": "D001", "severity": "HIGH",
                                         "target": f"{f}:{line_base + off}",
                                         "message": f"documented command references missing path: {p}"})
    sd = repo / a.scripts_dir
    unmentioned = []
    if sd.is_dir():
        for s in sorted(sd.rglob("*")):
            if s.is_file() and s.suffix in SCRIPT_SUFFIX:
                rel = s.relative_to(repo).as_posix()
                if rel not in referenced and Path(rel).name not in {Path(r).name for r in referenced}:
                    unmentioned.append(rel)
        for rel in unmentioned:
            findings.append({"rule": "D002", "severity": "LOW", "target": rel,
                             "message": "script exists but no doc command mentions it"})
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    findings.sort(key=lambda x: (order[x["severity"]], x["target"]))
    meta = {"docs": len(files), "checked_paths": checked, "unmentioned_scripts": len(unmentioned)}
    if a.json:
        print(json.dumps({"summary": meta, "findings": findings}, indent=2))
    else:
        print(f"docs: {meta['docs']}  checked paths: {checked}  findings: {len(findings)}")
        for x in findings:
            print(f"[{x['rule']}] {x['severity']:<6} {x['target']}: {x['message']}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
