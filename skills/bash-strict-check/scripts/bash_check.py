#!/usr/bin/env python3
"""bash-strict-check: static safety checks for POSIX/bash shell scripts (stdlib only, read-only)."""
import argparse
import json
import re
import sys
from pathlib import Path

RULES = {
    "B001": ("HIGH", "missing strict mode (set -euo pipefail)"),
    "B002": ("HIGH", "unquoted variable expansion"),
    "B003": ("HIGH", "eval used"),
    "B004": ("HIGH", "recursive rm -rf on a variable or root-like path"),
    "B005": ("MEDIUM", "curl/wget piped directly into a shell interpreter"),
    "B006": ("MEDIUM", "bare glob or ~ in rm argument"),
    "B007": ("MEDIUM", "command substitution in test without quotes"),
    "B008": ("LOW", "deprecated backtick command substitution"),
    "B009": ("LOW", "[[ ]] bashism in a #!/bin/sh script"),
}
VAR_EXP = re.compile(r"\$(?:\{[A-Za-z_][A-Za-z0-9_]*[^}]*\}|[A-Za-z_][A-Za-z0-9_]*)")
QUOTED = re.compile(r'"[^"\n]*"|\'[^\'\n]*\'')
PIPE_SH = re.compile(r"\b(curl|wget)\b[^|\n]*\|\s*(sudo\s+)?(ba|z|da)?sh\b")
RM_RF = re.compile(r"\brm\s+(?:-[a-zA-Z]*[rR][a-zA-Z]*f|-f[a-zA-Z]*[rR])\b(.*)$")


def strip_comments(line):
    out = []
    quote = None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote and (i == 0 or line[i - 1] != "\\"):
                quote = None
        elif ch in ("'", '"'):
            quote = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t;|&("):
            break
        out.append(ch)
    return "".join(out)


def check_text(text, name="<stdin>"):
    findings = []
    lines = text.splitlines()
    head = "\n".join(lines[:6])
    is_sh = bool(re.search(r"^#!\s*(?:/bin|/usr/bin/env)\s*sh(?:\s|$)", head, re.M))
    strict = bool(re.search(r"\bset\s+-[a-zA-Z]*[eE][a-zA-Z]*u", text)) and bool(
        re.search(r"pipefail", text)
    )
    if not strict and not re.search(r"^#!\s*.*\b(zsh|fish|python|node)\b", head):
        findings.append(dict(code="B001", severity="HIGH", file=name, line=1,
                             message="no strict mode; add 'set -euo pipefail'"))
    for lineno, raw in enumerate(lines, 1):
        line = strip_comments(raw)
        if not line.strip():
            continue
        # remove single-quoted literals first (no expansion inside)
        scanning = re.sub(r"'[^'\n]*'", "''", line)
        spans = [m.span() for m in QUOTED.finditer(scanning)]
        covered = set()
        for a, b in spans:
            covered.update(range(a, b))
        for m in VAR_EXP.finditer(scanning):
            if any(i in covered for i in range(m.start(), m.end())):
                continue
            # ${VAR:-default} unquoted is still risky; ${VAR//...} flagged too
            ctx = scanning[max(0, m.start() - 2):m.end() + 1]
            if "=" in ctx and re.match(r"^\s*(?:export\s+)?[A-Za-z_]\w*=", scanning):
                continue
            findings.append(dict(code="B002", severity="HIGH", file=name, line=lineno,
                                 message=f"unquoted variable {m.group(0)}"))
        if re.search(r"\beval\b", scanning):
            findings.append(dict(code="B003", severity="HIGH", file=name, line=lineno,
                                 message="eval executes interpolated strings"))
        rm = RM_RF.search(scanning)
        if rm:
            arg = rm.group(1)
            if re.search(r"\$\{?[A-Za-z_]|/(?:\s|$|;|\*)|--no-preserve-root", arg):
                findings.append(dict(code="B004", severity="HIGH", file=name, line=lineno,
                                     message="recursive force-delete on variable or root path"))
            elif re.search(r"(^|\s)(\*|\.[/*]?|~)(?:\s|;|$)", arg):
                findings.append(dict(code="B006", severity="MEDIUM", file=name, line=lineno,
                                     message="recursive delete with unscoped glob or home path"))
        if PIPE_SH.search(scanning):
            findings.append(dict(code="B005", severity="MEDIUM", file=name, line=lineno,
                                 message="remote download piped into a shell"))
        if re.search(r"\[[^\]\n]*\$\([^\)\n]*\)\s*\]", scanning):
            findings.append(dict(code="B007", severity="MEDIUM", file=name, line=lineno,
                                 message="unquoted command substitution inside [ ]"))
        if "`" in scanning:
            findings.append(dict(code="B008", severity="LOW", file=name, line=lineno,
                                 message="backtick substitution; prefer $(...)"))
        if is_sh and "[[" in scanning:
            findings.append(dict(code="B009", severity="LOW", file=name, line=lineno,
                                 message="[[ ]] is not POSIX sh"))
    return findings


def main():
    ap = argparse.ArgumentParser(description="Static safety checks for shell scripts")
    ap.add_argument("paths", nargs="+", help="shell script files or directories")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    files = []
    for p in args.paths:
        q = Path(p)
        if q.is_dir():
            files.extend(sorted(x for x in q.rglob("*") if x.is_file() and "git" not in x.parts))
        elif q.is_file():
            files.append(q)
        else:
            print(f"file not found: {p}", file=sys.stderr)
            return 2
    findings = []
    for f in files:
        try:
            findings.extend(check_text(f.read_text(encoding="utf-8", errors="replace"), str(f)))
        except OSError as e:
            print(f"read error: {e}", file=sys.stderr)
            return 2
    report = dict(files=len(files), findings=findings,
                  by_code={c: sum(1 for x in findings if x["code"] == c) for c in RULES})
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"files={report['files']} findings={len(findings)}")
        for f in findings:
            print(f"  [{f['severity']}] {f['code']} {f['file']}:{f['line']} {f['message']}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
