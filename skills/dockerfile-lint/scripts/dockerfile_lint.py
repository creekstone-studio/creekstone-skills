#!/usr/bin/env python3
"""Static checks for Dockerfile best practices and common security traps.

Read-only, offline, Python standard library only.
Exit codes: 0 clean, 1 errors found, 2 usage/input error.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SECRET_ENV = re.compile(r"^\s*ENV\s+.*(?<![A-Za-z0-9])(PASSWORD|SECRET|TOKEN|API_KEY|ACCESS_KEY|PRIVATE_KEY)", re.I)
PIPE_SH = re.compile(r"\b(curl|wget)\b[^|]*\|\s*(sh|bash)\b", re.I)
APT_INSTALL = re.compile(r"\bapt-get\s+install\b", re.I)
FROM_RE = re.compile(r"^\s*FROM\s+(--platform=\S+\s+)?(\S+)(?:\s+AS\s+(\S+))?", re.I)


def analyze(text, name="Dockerfile"):
    findings = []
    instructions = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        cont = line.endswith("\\")
        if cont:
            line = line[:-1].rstrip()
        m = re.match(r"^([A-Za-z]+)\s*(.*)$", line, re.S)
        if not m:
            continue
        instr, val = m.group(1).upper(), m.group(2).strip()
        instructions.append((lineno, instr, val, cont))
        if instr == "FROM":
            fm = FROM_RE.match(line)
            if fm:
                image = fm.group(2)
                if ":" not in image and "@" not in image:
                    findings.append((lineno, "D001", "error", f"FROM {image} has no tag or digest (implicit :latest)"))
                elif image.endswith(":latest"):
                    findings.append((lineno, "D001", "error", f"FROM {image} pins :latest, which is not reproducible"))
        if instr == "USER":
            if val.lower() in ("root", "0", "0:0"):
                findings.append((lineno, "D002", "error", "USER root explicitly grants root privileges"))
        if instr == "ENV" and SECRET_ENV.search(line):
            findings.append((lineno, "D011", "error", "ENV assigns a secret-like variable; bake secrets at runtime instead"))
        if instr == "RUN":
            if PIPE_SH.search(val):
                findings.append((lineno, "D008", "error", "RUN pipes curl/wget into a shell; pin and verify downloads"))
            if APT_INSTALL.search(val):
                if "--no-install-recommends" not in val:
                    findings.append((lineno, "D003", "warning", "apt-get install without --no-install-recommends"))
                if "rm -rf /var/lib/apt/lists" not in val:
                    findings.append((lineno, "D003", "warning", "apt-get cache not cleaned in the same layer"))
        if instr in ("COPY", "ADD") and re.match(r"^\S+\s+\S+", val) and val.split()[0] == ".":
            findings.append((lineno, "D004", "warning", "COPY . . copies the whole build context and busts layer cache"))
        if instr == "ADD" and re.match(r"^https?://", val):
            findings.append((lineno, "D009", "info", "ADD with a remote URL is less predictable than RUN curl + verification"))
    kinds = [i for _, i, _, _ in instructions]
    froms = [v for _, i, v, _ in instructions if i == "FROM"]
    if not froms:
        findings.append((1, "D000", "error", "no FROM instruction found"))
    if "USER" not in kinds:
        findings.append((len(text.splitlines()) or 1, "D002", "error", "no USER instruction; container runs as root by default"))
    if "CMD" not in kinds and "ENTRYPOINT" not in kinds:
        findings.append((len(text.splitlines()) or 1, "D010", "error", "no CMD or ENTRYPOINT instruction"))
    if "HEALTHCHECK" not in kinds:
        findings.append((len(text.splitlines()) or 1, "D005", "info", "no HEALTHCHECK defined"))
    if "EXPOSE" not in kinds:
        findings.append((len(text.splitlines()) or 1, "D007", "info", "no EXPOSE documented"))
    if len(froms) > 1:
        for _, i, v, _ in instructions:
            if i == "FROM" and not re.search(r"\bAS\s+\S+", v, re.I):
                findings.append((_, "D006", "warning", "multi-stage build stage has no AS alias"))
                break
    return {"file": name, "instructions": len(instructions), "findings": [
        {"line": ln, "code": code, "severity": sev, "message": msg} for ln, code, sev, msg in findings
    ]}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path", nargs="?", default="Dockerfile", help="Dockerfile path")
    ap.add_argument("--strict", action="store_true", help="also fail on warnings")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    p = Path(args.path)
    if not p.is_file():
        print(f"not a file: {p}", file=sys.stderr)
        return 2
    rep = analyze(p.read_text(encoding="utf-8", errors="replace"), str(p))
    f = rep["findings"]
    errors = sum(1 for x in f if x["severity"] == "error")
    warnings = sum(1 for x in f if x["severity"] == "warning")
    rep["errors"] = errors
    rep["warnings"] = warnings
    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        print(f"{p}: instructions={rep['instructions']} errors={errors} warnings={warnings}")
        for x in f:
            print(f"  L{x['line']:<3} [{x['severity']:<7}] {x['code']} {x['message']}")
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
