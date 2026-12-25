#!/usr/bin/env python3
"""Check gitignore rule coverage and test whether paths are ignored.

Read-only, offline, Python standard library only.
Exit codes: 0 clean, 1 findings, 2 usage/input error.
"""
import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_SENSITIVE = [
    ".env", ".env.local", ".env.production", "*.pem", "*.key",
    "id_rsa", "id_ed25519", "credentials.json", "service-account*.json",
    "node_modules/", "dist/", "build/", "__pycache__/", "*.pyc",
    ".DS_Store", "*.log", "coverage/", ".pytest_cache/",
]


def compile_rule(pattern):
    """Return (regex, negated, dir_only) for a gitignore pattern."""
    raw = pattern.rstrip(" \t")
    if not raw or raw.startswith("#"):
        return None
    negated = raw.startswith("!")
    if negated:
        raw = raw[1:]
    if not raw:
        return None
    dir_only = raw.endswith("/")
    if dir_only:
        raw = raw.rstrip("/")
    anchored = raw.startswith("/")
    if anchored:
        raw = raw[1:]
    if not raw:
        return None
    base = "" if ("/" in raw or anchored) else "**/"
    body = ""
    i = 0
    while i < len(raw):
        c = raw[i]
        if c == "*":
            if raw[i:i + 3] == "**/":
                body += "(?:.*/)?"
                i += 3
                continue
            if raw[i:i + 2] == "**":
                body += ".*"
                i += 2
                continue
            body += "[^/]*"
            i += 1
        elif c == "?":
            body += "[^/]"
            i += 1
        elif c == "[":
            j = raw.find("]", i + 1)
            if j == -1:
                body += r"\["
                i += 1
            else:
                body += raw[i:j + 1]
                i = j + 1
        else:
            body += re.escape(c)
            i += 1
    prefix = "" if anchored else "(?:.*/)?"
    if base == "**/":
        regex = "(?:^|/)" + body + ("(?:/.*)?$" if dir_only else "$")
    else:
        regex = "^" + prefix + body + ("(?:/.*)?$" if dir_only else "$")
    return re.compile(regex), negated, dir_only


def load_gitignore(path):
    rules = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        c = compile_rule(line)
        if c:
            regex, negated, dir_only = c
            rules.append({"line": lineno, "pattern": line.strip(), "regex": regex,
                          "negated": negated, "dir_only": dir_only})
    return rules


def is_ignored(rel_path, rules, is_dir=False):
    p = rel_path.strip("/")
    parts = p.split("/")
    ignored = False
    for r in rules:
        if r["negated"] and not ignored:
            continue
        if not r["negated"] and ignored:
            continue
        target = p if not r["dir_only"] else p
        if r["dir_only"] and not is_dir:
            # a directory-only rule still applies to any ancestor directory
            matched = False
            for k in range(1, len(parts)):
                if r["regex"].search("/".join(parts[:k])):
                    matched = True
                    break
            if not matched:
                continue
        elif r["regex"].search(target):
            pass
        else:
            continue
        ignored = not r["negated"]
    return ignored


def audit_coverage(rules, sensitive):
    gaps = []
    covered = []
    for sample in sensitive:
        is_dir = sample.endswith("/")
        probe = sample.rstrip("/")
        if is_dir:
            probe += "/anyfile.txt"
        if is_ignored(probe, rules, is_dir=False):
            covered.append(sample)
        else:
            gaps.append(sample)
    return covered, gaps


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".", help="project root")
    ap.add_argument("--gitignore", help="explicit .gitignore path")
    ap.add_argument("--check", nargs="*", default=[], help="paths to test for ignore status")
    ap.add_argument("--strict", action="store_true", help="fail on warnings as well")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    root = Path(args.root)
    gi = Path(args.gitignore) if args.gitignore else root / ".gitignore"
    if not gi.is_file():
        print(f"missing .gitignore: {gi}", file=sys.stderr)
        return 2
    rules = load_gitignore(gi)
    covered, gaps = audit_coverage(rules, DEFAULT_SENSITIVE)
    checked = []
    for raw in args.check:
        p = raw.strip("/")
        checked.append({"path": raw, "ignored": is_ignored(p, rules, is_dir=raw.endswith("/"))})
    not_ignored = [c["path"] for c in checked if not c["ignored"]]
    findings = list(gaps) + [f"not ignored: {p}" for p in not_ignored]
    out = {
        "gitignore": str(gi),
        "rule_count": len(rules),
        "covered": covered,
        "coverage_gaps": gaps,
        "checked": checked,
        "findings": findings,
    }
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"rules: {len(rules)}  covered: {len(covered)}/{len(covered) + len(gaps)}")
        if gaps:
            print("coverage gaps:")
            for g in gaps:
                print(f"  - {g}")
        for c in checked:
            print(f"  {'IGNORED ' if c['ignored'] else 'TRACKED '} {c['path']}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
