#!/usr/bin/env python3
"""http-header-audit: static audit of HTTP security headers in server configs (stdlib only, read-only)."""
import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED = {
    "content-security-policy": ("HIGH", "H001"),
    "strict-transport-security": ("MEDIUM", "H002"),
    "x-content-type-options": ("MEDIUM", "H003"),
    "x-frame-options": ("MEDIUM", "H004"),
    "referrer-policy": ("LOW", "H005"),
}
BAD_VALUES = {
    "x-frame-options": (r"allow-from", "H101", "X-Frame-Options ALLOW-FROM is obsolete"),
    "strict-transport-security": (r"max-age\s*=?\s*0\b|max-age\s+0\b", "H102", "HSTS max-age=0 disables HSTS"),
    "content-security-policy": (r"'unsafe-inline'", "H103", "CSP allows unsafe-inline scripts"),
    "x-content-type-options": (r"nosniff\s*,\s*sniff", "H104", "conflicting nosniff value"),
}
SET_PATTERNS = [
    re.compile(r"add_header\s+['\"]?([A-Za-z0-9-]+)['\"]?\s+(.+?)(?:;|\s*$)", re.I),
    re.compile(r"Header\s+(?:always\s+)?set\s+['\"]?([A-Za-z0-9-]+)['\"]?\s+(.+)", re.I),
    re.compile(r"(?:setHeader|header|set)\s*\(\s*['\"]([A-Za-z0-9-]+)['\"]\s*,\s*(.+?)\s*\)", re.I),
    re.compile(r"['\"]([A-Za-z0-9-]+)['\"]\s*[:=]\s*['\"]([^'\"]+)['\"]", re.I),
]
META = re.compile(r"<meta\s+[^>]*http-equiv\s*=\s*['\"]([A-Za-z0-9-]+)['\"][^>]*content\s*=\s*['\"]([^'\"]+)['\"]", re.I)


def audit_text(text, name):
    found = {}
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for m in META.finditer(line):
            k = m.group(1).lower()
            if k in REQUIRED:
                found.setdefault(k, (lineno, m.group(2)))
        for pat in SET_PATTERNS:
            for m in pat.finditer(line):
                k = m.group(1).lower()
                if k in REQUIRED:
                    found.setdefault(k, (lineno, m.group(2).strip()))
    for k, (sev, code) in REQUIRED.items():
        if k not in found:
            findings.append(dict(code=code, severity=sev, file=name, line=0, header=k,
                                 message=f"missing security header: {k}"))
    for k, (lineno, val) in found.items():
        bad = BAD_VALUES.get(k)
        if bad and re.search(bad[0], val, re.I):
            findings.append(dict(code=bad[1], severity="MEDIUM", file=name, line=lineno,
                                 header=k, message=f"{bad[2]} ({k}: {val[:60]})"))
    return found, findings


def main():
    ap = argparse.ArgumentParser(description="Audit HTTP security headers in configs")
    ap.add_argument("paths", nargs="+", help="nginx/apache/express config or HTML files, or directories")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--require", default=",".join(REQUIRED),
                    help="comma-separated header names to require (default: all five)")
    args = ap.parse_args()
    wanted = {x.strip().lower() for x in args.require.split(",") if x.strip()}
    files = []
    for p in args.paths:
        q = Path(p)
        if q.is_dir():
            files.extend(sorted(x for x in q.rglob("*") if x.is_file()))
        elif q.is_file():
            files.append(q)
        else:
            print(f"file not found: {p}", file=sys.stderr)
            return 2
    findings = []
    summary = {}
    for f in files:
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            print(f"read error: {e}", file=sys.stderr)
            return 2
        found, fs = audit_text(text, str(f))
        summary[str(f)] = sorted(found)
        findings.extend(x for x in fs if x.get("header") in wanted)
    report = dict(files=len(files), headers=summary, findings=findings)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"files={report['files']} findings={len(findings)}")
        for f in findings:
            print(f"  [{f['severity']}] {f['code']} {f['file']}:{f['line']} {f['message']}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
