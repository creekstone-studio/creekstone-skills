#!/usr/bin/env python3
"""Static risk scan over a unified diff before code review.

Reads a `git diff` file, splits it per file and flags review risks:
large changes, debug residue, conflict markers, secret-looking
assignments, sensitive files, missing tests and manifest/lock drift.
Offline, read-only, Python standard library only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

LOCK_FILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock",
              "Pipfile.lock", "go.sum", "Cargo.lock", "Gemfile.lock"}
MANIFESTS = {"package.json", "pyproject.toml", "Pipfile", "go.mod", "Cargo.toml", "Gemfile"}
SOURCE_EXT = {".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".java", ".rb", ".rs", ".kt", ".php", ".cs"}
DEBUG_PATTERNS = [
    (r"\bconsole\.log\(", "console.log"),
    (r"\bdebugger\b", "debugger"),
    (r"\bpdb\.set_trace\(", "pdb.set_trace"),
    (r"\bbinding\.pry\b", "binding.pry"),
    (r"\bvar_dump\(", "var_dump"),
    (r"(?<![\w.])print\(", "print("),
    (r"\bpprint\(", "pprint("),
]
SECRET_RE = re.compile(r"(?i)\b(?:api[_-]?key|secret|password|passwd|token|access[_-]?key)\b\s*[:=]\s*['\"][A-Za-z0-9_\-/+]{12,}['\"]")
CONFLICT_RE = re.compile(r"^(<{7}|={7}|>{7})(\s|$)")


def parse_diff(text):
    files, cur = [], None
    for line in text.splitlines():
        if line.startswith("diff --git "):
            parts = line.split()
            path = parts[-1][2:] if len(parts) >= 3 and parts[-1].startswith("b/") else (parts[-1] if parts else "")
            cur = {"path": path, "added": [], "added_count": 0, "removed": 0}
            files.append(cur)
        elif cur is None:
            continue
        elif line.startswith(("+++", "---")):
            continue
        elif line.startswith("+"):
            cur["added"].append(line[1:])
            cur["added_count"] += 1
        elif line.startswith("-"):
            cur["removed"] += 1
    return files


def find(rule, severity, target, message):
    return {"rule": rule, "severity": severity, "target": target, "message": message}


def audit(files, max_lines):
    out = []
    paths = [f["path"] for f in files]
    has_test = any("test" in p.lower() or "spec" in p.lower() for p in paths)
    has_source = any(Path(p).suffix in SOURCE_EXT for p in paths)
    basenames = {Path(p).name for p in paths}
    if has_source and not has_test:
        out.append(find("R004", "MEDIUM", "diff", "source files changed but no test file appears in the diff"))
    if basenames & LOCK_FILES and not (basenames & MANIFESTS):
        out.append(find("R005", "LOW", ",".join(sorted(basenames & LOCK_FILES)),
                        "lockfile changed without its manifest"))
    if basenames & MANIFESTS and not (basenames & LOCK_FILES):
        out.append(find("R005", "LOW", ",".join(sorted(basenames & MANIFESTS)),
                        "manifest changed without regenerating the lockfile"))
    for f in files:
        p = f["path"]
        low = p.lower()
        changed = f["added_count"] + f["removed"]
        if changed > max_lines:
            out.append(find("R001", "HIGH", p, f"large change: {changed} changed lines (>{max_lines})"))
        if p.startswith(".env") or low.endswith((".pem", ".key", "credentials", "id_rsa", ".p12")):
            out.append(find("R008", "HIGH", p, "sensitive file changed"))
        seen = {}
        for line in f["added"]:
            for pat, label in DEBUG_PATTERNS:
                if re.search(pat, line):
                    seen.setdefault(("R002", label), 0)
                    seen[("R002", label)] += 1
            if re.search(r"\b(TODO|FIXME|HACK|XXX)\b", line):
                seen[("R003", "todo")] = seen.get(("R003", "todo"), 0) + 1
            if CONFLICT_RE.match(line.strip()):
                seen[("R006", "conflict")] = seen.get(("R006", "conflict"), 0) + 1
            if SECRET_RE.search(line):
                seen[("R007", "secret")] = seen.get(("R007", "secret"), 0) + 1
        for (rule, label), n in seen.items():
            sev = {"R002": "MEDIUM", "R003": "LOW", "R006": "HIGH", "R007": "HIGH"}[rule]
            msg = {"R002": f"debug residue: {label} in {n} added line(s)",
                   "R003": f"{n} new TODO/FIXME/HACK comment(s)",
                   "R006": f"{n} merge conflict marker(s) added",
                   "R007": f"{n} hard-coded secret-looking assignment(s)"}[rule]
            out.append(find(rule, sev, p, msg))
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    out.sort(key=lambda x: (order[x["severity"]], x["rule"], x["target"]))
    return out, {"files": len(files), "added": sum(f["added_count"] for f in files),
                 "removed": sum(f["removed"] for f in files)}


def main():
    ap = argparse.ArgumentParser(description="Scan a unified diff for code review risks.")
    ap.add_argument("diff", help="path to a unified diff file (git diff > change.diff)")
    ap.add_argument("--max-lines", type=int, default=300, help="changed-line threshold for R001 (default 300)")
    ap.add_argument("--json", action="store_true", help="emit JSON")
    a = ap.parse_args()
    try:
        text = Path(a.diff).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        print(f"error: cannot read {a.diff}: {e}", file=sys.stderr)
        sys.exit(2)
    files = parse_diff(text)
    if not files:
        print("error: no unified diff sections found (expected 'diff --git' headers)", file=sys.stderr)
        sys.exit(2)
    findings, stats = audit(files, a.max_lines)
    if a.json:
        print(json.dumps({"stats": stats, "findings": findings,
                          "by_severity": {s: sum(1 for f in findings if f["severity"] == s)
                                          for s in ("HIGH", "MEDIUM", "LOW")}}, indent=2))
    else:
        print(f"diff: {stats['files']} file(s), +{stats['added']} -{stats['removed']}, {len(findings)} finding(s)")
        for f in findings:
            print(f"[{f['rule']}] {f['severity']:<6} {f['target']}: {f['message']}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
