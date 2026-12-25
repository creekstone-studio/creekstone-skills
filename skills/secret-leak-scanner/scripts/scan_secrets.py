#!/usr/bin/env python3
"""Scan files or directories for hard-coded secrets before they reach git.

Usage:
  python3 scan_secrets.py [paths...] [--json] [--exclude DIR[,DIR]] [--max-size KB]
Exit codes: 0 = clean, 1 = findings, 2 = usage error.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

RULES = [
    ("aws-access-key", "high", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token", "high", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b")),
    ("slack-token", "high", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("google-api-key", "high", re.compile(r"\bAIza[0-9A-Za-z_\-]{30,}\b")),
    ("stripe-live-key", "high", re.compile(r"\b(?:sk|rk)_live_[0-9A-Za-z]{16,}\b")),
    ("private-key-block", "high", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("jwt", "medium", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    ("slack-webhook", "medium", re.compile(r"https://hooks\.slack\.com/services/T[A-Z0-9]+/B[A-Z0-9]+/[A-Za-z0-9]+")),
    ("openai-key", "medium", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("generic-assignment", "low", re.compile(
        r"(?i)\b(?:api[_-]?key|secret|token|password|passwd|access[_-]?key)\b\s*[:=]\s*['\"]([^'\"]{10,})['\"]")),
]

DEFAULT_EXCLUDE = {".git", "node_modules", "dist", "build", "vendor", ".venv", "venv", "__pycache__", ".next", "target"}
SKIP_SUFFIX = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".gz", ".tar", ".woff", ".woff2", ".ttf", ".mp4", ".bin", ".lock"}
SKIP_FILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml"}


def redact(s):
    s = s.strip()
    if len(s) <= 8:
        return s[:2] + "***"
    return s[:4] + "..." + s[-2:]


def iter_files(paths, excludes, max_bytes):
    for p in paths:
        pp = Path(p)
        if pp.is_file():
            yield pp
            continue
        for root, dirs, files in os.walk(pp):
            dirs[:] = [d for d in dirs if d not in excludes]
            for f in files:
                fp = Path(root) / f
                if f in SKIP_FILES or fp.suffix.lower() in SKIP_SUFFIX:
                    continue
                try:
                    if fp.stat().st_size > max_bytes:
                        continue
                except OSError:
                    continue
                yield fp


def scan_file(fp):
    hits = []
    try:
        text = fp.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return hits
    if "\x00" in text[:4096]:
        return hits
    for i, line in enumerate(text.splitlines(), 1):
        if len(line) > 4000:
            line = line[:4000]
        for rule, severity, rx in RULES:
            for m in rx.finditer(line):
                raw = m.group(1) if m.lastindex else m.group(0)
                hits.append({
                    "rule": rule, "severity": severity, "file": str(fp), "line": i,
                    "match": redact(m.group(0)), "secret_preview": redact(raw),
                })
    return hits


def main():
    ap = argparse.ArgumentParser(description="Scan for hard-coded secrets.")
    ap.add_argument("paths", nargs="*", default=["."])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--exclude", default=",".join(sorted(DEFAULT_EXCLUDE)))
    ap.add_argument("--max-size", type=int, default=1024, help="max file size in KB (default 1024)")
    args = ap.parse_args()

    excludes = {x.strip() for x in args.exclude.split(",") if x.strip()}
    hits = []
    scanned = 0
    for fp in iter_files(args.paths or ["."], excludes, args.max_size * 1024):
        scanned += 1
        hits.extend(scan_file(fp))

    hits.sort(key=lambda h: (h["file"], h["line"], h["rule"]))
    order = {"high": 0, "medium": 1, "low": 2}
    summary = {"high": 0, "medium": 0, "low": 0}
    for h in hits:
        summary[h["severity"]] += 1

    if args.json:
        print(json.dumps({"files_scanned": scanned, "total": len(hits), "summary": summary, "findings": hits}, ensure_ascii=False, indent=2))
    else:
        print(f"scanned {scanned} files, {len(hits)} finding(s): high={summary['high']} medium={summary['medium']} low={summary['low']}")
        for h in hits:
            print(f"  [{h['severity'].upper()}] {h['rule']} {h['file']}:{h['line']}  {h['match']}")
        if not hits:
            print("no secrets found")
    return 1 if hits else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
