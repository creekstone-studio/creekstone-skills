#!/usr/bin/env python3
"""toml-config-check: TOML syntax, duplicate key and risky setting audit (stdlib only)."""
import argparse
import json
import re
import sys
from pathlib import Path

try:
    import tomllib
except ImportError:  # Python < 3.11
    tomllib = None

SEC_TABLE = re.compile(r"^\s*\[{1,2}\s*([A-Za-z0-9_.\-\"']+)\s*\]{1,2}\s*(?:#.*)?$")
KEY_VAL = re.compile(r"^\s*([A-Za-z0-9_.\-\"']+)\s*=\s*(.+?)\s*(?:#.*)?$")
RISKY = [
    (re.compile(r"\b(?:debug|verbose)\s*=\s*true\b", re.I), "L001", "MEDIUM", "debug logging enabled"),
    (re.compile(r"\b(?:verify_ssl|verify_tls|ssl_verify|tls_verify)\s*=\s*false\b", re.I),
     "L002", "HIGH", "TLS verification disabled"),
    (re.compile(r"\bhost\s*=\s*['\"]0\.0\.0\.0['\"]", re.I), "L003", "MEDIUM", "binds to all interfaces"),
    (re.compile(r"\b(?:password|secret|token|api_key)\s*=\s*['\"][^'\"$\s]{4,}['\"]", re.I),
     "L004", "HIGH", "hard-coded credential in config"),
    (re.compile(r"\ballow_origins\s*=\s*\[\s*['\"]\*['\"]", re.I), "L005", "MEDIUM", "wildcard CORS origin"),
    (re.compile(r"\b(?:insecure|allow_insecure)\s*=\s*true\b", re.I), "L006", "HIGH", "insecure flag enabled"),
]


def check_text(text, name):
    findings = []
    seen = {}
    current = ""
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = SEC_TABLE.match(line)
        if m:
            current = m.group(1).strip("\"'")
            continue
        m = KEY_VAL.match(line)
        if m:
            key = m.group(1).strip("\"'")
            full = f"{current}.{key}" if current else key
            if full in seen:
                findings.append(dict(code="L000", severity="HIGH", file=name, line=lineno,
                                     message=f"duplicate key '{full}' (first at line {seen[full]})"))
            else:
                seen[full] = lineno
        for pat, code, sev, msg in RISKY:
            if pat.search(line):
                findings.append(dict(code=code, severity=sev, file=name, line=lineno,
                                     message=msg))
    if tomllib is not None:
        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError as e:
            findings.append(dict(code="L007", severity="HIGH", file=name, line=0,
                                 message=f"TOML syntax error: {e}"))
            return findings, None
        return findings, data
    return findings, None


def main():
    ap = argparse.ArgumentParser(description="Check TOML config syntax, duplicate keys and risky settings")
    ap.add_argument("paths", nargs="+", help="TOML files or directories")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    files = []
    for p in args.paths:
        q = Path(p)
        if q.is_dir():
            files.extend(sorted(x for x in q.rglob("*") if x.is_file() and x.suffix.lower() in (".toml", ".tl")))
        elif q.is_file():
            files.append(q)
        else:
            print(f"file not found: {p}", file=sys.stderr)
            return 2
    findings = []
    parsed = {}
    for f in files:
        try:
            fs, data = check_text(f.read_text(encoding="utf-8", errors="replace"), str(f))
        except OSError as e:
            print(f"read error: {e}", file=sys.stderr)
            return 2
        findings.extend(fs)
        parsed[str(f)] = sorted(data.keys()) if isinstance(data, dict) else []
    report = dict(files=len(files), parser="tomllib" if tomllib else "line-only",
                  top_level_keys=parsed, findings=findings)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"files={report['files']} parser={report['parser']} findings={len(findings)}")
        for x in findings:
            print(f"  [{x['severity']}] {x['code']} {x['file']}:{x['line']} {x['message']}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
