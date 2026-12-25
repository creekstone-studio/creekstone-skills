#!/usr/bin/env python3
"""Audit file permissions for world-writable files, exposed secrets and setuid bits.

Read-only, offline, Python standard library only.
Exit codes: 0 clean, 1 errors found, 2 usage/input error.
"""
import argparse
import json
import stat
import sys
from pathlib import Path

SENSITIVE = (".env", ".pem", ".key", "id_rsa", "id_ed25519", "credentials.json",
             "service-account.json", ".npmrc", ".netrc")
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}


def is_sensitive(p):
    n = p.name.lower()
    return any(n == s or n.endswith(s) or n.startswith(s + ".") for s in SENSITIVE)


def octal(mode):
    return oct(stat.S_IMODE(mode))[2:].zfill(3)


def audit(root, skip=()):
    root = Path(root)
    if not root.is_dir():
        return None
    findings = []
    scanned = 0
    for p in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS or part in skip for part in p.relative_to(root).parts):
            continue
        try:
            st = p.lstat()
        except OSError:
            continue
        scanned += 1
        mode = st.st_mode
        rel = str(p.relative_to(root))
        if stat.S_ISLNK(mode):
            continue
        if mode & stat.S_IWOTH:
            findings.append({"code": "P001", "severity": "error", "path": rel,
                             "mode": octal(mode), "message": "world-writable file"})
        if mode & (stat.S_ISUID | stat.S_ISGID):
            findings.append({"code": "P004", "severity": "error", "path": rel,
                             "mode": octal(mode), "message": "setuid or setgid bit set"})
        if is_sensitive(p) and mode & 0o077:
            findings.append({"code": "P002", "severity": "error", "path": rel,
                             "mode": octal(mode), "message": "sensitive file readable by group or others"})
        if stat.S_ISREG(mode) and mode & stat.S_IXUSR and p.suffix in (".sh", ".py", ".bash", ".zsh"):
            try:
                first = p.open("rb").read(2)
            except OSError:
                first = b""
            if first != b"#!":
                findings.append({"code": "P003", "severity": "warning", "path": rel,
                                 "mode": octal(mode), "message": "executable script has no shebang"})
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"root": str(root), "scanned": scanned, "errors": errors,
            "warnings": warnings, "findings": findings}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".", help="directory to audit")
    ap.add_argument("--skip", nargs="*", default=[], help="extra directory names to skip")
    ap.add_argument("--strict", action="store_true", help="also fail on warnings")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    rep = audit(args.root, args.skip)
    if rep is None:
        print(f"not a directory: {args.root}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        print(f"scanned={rep['scanned']} errors={rep['errors']} warnings={rep['warnings']}")
        for f in rep["findings"]:
            print(f"  [{f['severity']:<7}] {f['code']} {f['mode']} {f['path']} -> {f['message']}")
    return 1 if rep["errors"] or (args.strict and rep["warnings"]) else 0


if __name__ == "__main__":
    sys.exit(main())
