#!/usr/bin/env python3
"""Lint GitHub Actions workflow YAML for pinning, permissions and secret leaks.

Read-only, offline, Python standard library only.
Exit codes: 0 clean, 1 errors found, 2 usage/input error.
"""
import argparse
import json
import re
import sys
from pathlib import Path

FLOAT_REF = re.compile(r"@(?:main|master|dev|latest|HEAD)$", re.I)
PINNED_REF = re.compile(r"@(?:v\d+(?:\.\d+)*|[0-9a-f]{40})$", re.I)
SECRET_ECHO = re.compile(r"\b(?:echo|printf|console\.log|write-host)\b.*\$\{\{\s*secrets\.", re.I)
TRIGGER = re.compile(r"^\s{0,2}([A-Za-z_][\w-]*)\s*:\s*(.*)$")


def lint(text, name):
    findings = []

    def add(code, sev, line, msg):
        findings.append({"file": name, "line": line, "code": code, "severity": sev, "message": msg})

    lines = text.splitlines()
    triggers = set()
    in_on = False
    for lineno, raw in enumerate(lines, 1):
        m = TRIGGER.match(raw)
        if m and m.group(1) == "on":
            in_on = True
            continue
        if in_on and m:
            in_on = False
        if in_on:
            km = re.match(r"^\s{2}([A-Za-z_][\w-]*)\s*:", raw)
            if km:
                triggers.add(km.group(1))
        if "uses:" in raw:
            um = re.search(r"uses:\s*['\"]?([^\s'\"]+)", raw)
            if um:
                ref = um.group(1)
                if "@" not in ref:
                    add("A001", "error", lineno, f"uses {ref!r} is not pinned to a tag or SHA")
                elif FLOAT_REF.search(ref):
                    add("A002", "error", lineno, f"uses {ref!r} tracks a floating branch")
                elif not PINNED_REF.search(ref):
                    add("A001", "warning", lineno, f"uses {ref!r} uses a non-standard ref; pin a version or SHA")
        if "run:" in raw and SECRET_ECHO.search(raw):
            add("A005", "error", lineno, "run step prints a secret expression to the workflow log")
        if re.search(r"^\s*permissions:\s*write-all\b", raw, re.I):
            add("A004", "error", lineno, "permissions: write-all grants excessive GITHUB_TOKEN scope")
    if "pull_request_target" in triggers and "checkout" in text:
        add("A006", "warning", 1, "pull_request_target with checkout can expose secrets to untrusted PR code")
    if not re.search(r"(?m)^\s*timeout-minutes\s*:", text):
        add("A003", "warning", 1, "no job-level timeout-minutes; stuck jobs can burn the full runner limit")
    if not re.search(r"(?m)^\s*concurrency\s*:", text):
        add("A007", "info", 1, "no concurrency group; duplicate runs are not cancelled")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"file": name, "errors": errors, "warnings": warnings, "findings": findings}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path", nargs="?", default=".github/workflows", help="workflow file or directory")
    ap.add_argument("--strict", action="store_true", help="also fail on warnings")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    p = Path(args.path)
    if p.is_file():
        files = [p]
    elif p.is_dir():
        files = sorted(list(p.glob("*.yml")) + list(p.glob("*.yaml")))
    else:
        print(f"not found: {p}", file=sys.stderr)
        return 2
    if not files:
        print(f"no workflow files under {p}", file=sys.stderr)
        return 2
    results = [lint(f.read_text(encoding="utf-8", errors="replace"), str(f)) for f in files]
    errors = sum(r["errors"] for r in results)
    warnings = sum(r["warnings"] for r in results)
    out = {"files": len(results), "errors": errors, "warnings": warnings, "results": results}
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"files={len(results)} errors={errors} warnings={warnings}")
        for r in results:
            for f in r["findings"]:
                print(f"  {Path(f['file']).name}:L{f['line']} [{f['severity']:<7}] {f['code']} {f['message']}")
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
