#!/usr/bin/env python3
"""Deterministic code review risk audit for unified diffs (offline, stdlib only)."""
import argparse
import json
import re
import sys
from pathlib import Path

FILE_RE = re.compile(r"^diff --git a/(.+?) b/(.+)$")
HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
PATH_RE = re.compile(r"^\+\+\+ b/(.+)$")

SENSITIVE = re.compile(
    r"(^|/)(?:\.env[^/]*|\.npmrc|\.pypirc|id_rsa|id_ed25519|\.aws|credentials|secrets?|"
    r"migrations?|schema\.sql|Dockerfile|docker-compose|\.github/workflows|k8s|kubernetes|"
    r"terraform|auth|payment|billing|admin|package\.json|requirements\.txt|pyproject\.toml)"
    r"|\.(pem|key|p12|pfx|jks)$", re.I)
TEST_FILE = re.compile(r"(^|/)(tests?|__tests__)/|(^|/)(test_|_test\.|\.test\.|\.spec\.)", re.I)
LOCK_FILE = re.compile(r"(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|poetry\.lock|uv\.lock)$", re.I)
DANGEROUS_ADD = [
    ("R005", re.compile(r"\b(?:eval|exec)\s*\(")),
    ("R005", re.compile(r"shell\s*=\s*True")),
    ("R005", re.compile(r"innerHTML\s*=|dangerouslySetInnerHTML")),
    ("R005", re.compile(r"(?:password|passwd|api_key|apikey|secret)\s*[:=]\s*['\"][^'\"]{4,}['\"]", re.I)),
    ("R005", re.compile(r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY|AKIA[0-9A-Z]{16}")),
    ("R005", re.compile(r"chmod\s+(?:-R\s+)?777|\bcurl\b[^|]*\|\s*(?:ba)?sh")),
]
TODO_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b")


def parse_diff(text):
    files = []
    cur = None
    add_lines = []
    del_lines = []
    for raw in text.splitlines():
        if raw.startswith("diff --git "):
            if cur is not None:
                cur["added_lines"] = add_lines
                cur["removed_lines"] = del_lines
                files.append(cur)
            m = FILE_RE.match(raw)
            cur = {"path": m.group(2) if m else raw.split()[-1], "added": 0, "removed": 0,
                   "hunks": 0, "added_lines": [], "removed_lines": []}
            add_lines, del_lines = [], []
        elif cur is None:
            continue
        elif raw.startswith("+++ "):
            m = PATH_RE.match(raw)
            if m and m.group(1) != "/dev/null":
                cur["path"] = m.group(1)
        elif HUNK_RE.match(raw):
            cur["hunks"] += 1
        elif raw.startswith("+") and not raw.startswith("+++"):
            cur["added"] += 1
            add_lines.append(raw[1:])
        elif raw.startswith("-") and not raw.startswith("---"):
            cur["removed"] += 1
            del_lines.append(raw[1:])
    if cur is not None:
        cur["added_lines"] = add_lines
        cur["removed_lines"] = del_lines
        files.append(cur)
    return files


def audit(files, max_lines):
    findings = []
    checklist = []
    total_add = total_del = 0
    for f in files:
        path = f["path"]
        add, rem = f["added"], f["removed"]
        total_add += add
        total_del += rem
        f["codes"] = []
        if SENSITIVE.search(path):
            f["codes"].append("R001")
            findings.append(dict(code="R001", severity="HIGH", path=path,
                                 message="Sensitive or high-impact path changed"))
        if add + rem > max_lines:
            f["codes"].append("R002")
            findings.append(dict(code="R002", severity="MEDIUM", path=path,
                                 message=f"Large change ({add + rem} lines > {max_lines})"))
        if add + rem >= 10 and rem / (add + rem) > 0.5:
            f["codes"].append("R003")
            findings.append(dict(code="R003", severity="HIGH", path=path,
                                 message="Deletion-dominated change (>50% removed)"))
        todos = [l.strip()[:100] for l in f["added_lines"] if TODO_RE.search(l)]
        if todos:
            f["codes"].append("R004")
            findings.append(dict(code="R004", severity="MEDIUM", path=path,
                                 message=f"{len(todos)} new TODO/FIXME/HACK marker(s)"))
        for line in f["added_lines"]:
            for code, rx in DANGEROUS_ADD:
                if rx.search(line):
                    if code not in f["codes"]:
                        f["codes"].append(code)
                    findings.append(dict(code=code, severity="HIGH", path=path,
                                         message="Potentially dangerous literal added",
                                         snippet=line.strip()[:120]))
                    break
        if TEST_FILE.search(path) and rem > 0:
            f["codes"].append("R006")
            findings.append(dict(code="R006", severity="MEDIUM", path=path,
                                 message="Test file modified with deletions"))
        if LOCK_FILE.search(path):
            f["codes"].append("R007")
            findings.append(dict(code="R007", severity="LOW", path=path,
                                 message="Lock file changed"))
        f["risk"] = ("HIGH" if any(x["severity"] == "HIGH" for x in findings if x["path"] == path)
                     else "MEDIUM" if f["codes"] else "LOW")
        del f["added_lines"], f["removed_lines"]

    has_test = any(TEST_FILE.search(f["path"]) for f in files)
    has_code = any(f["path"].endswith((".py", ".js", ".ts", ".go", ".java", ".rs", ".rb", ".c", ".cpp")) for f in files)
    if has_code and not has_test:
        findings.append(dict(code="R008", severity="LOW", path="<diff>",
                             message="Code changed without any test file in the diff"))

    sev = {"HIGH": 5, "MEDIUM": 2, "LOW": 1}
    score = sum(sev.get(x["severity"], 0) for x in findings)
    level = "HIGH" if any(x["severity"] == "HIGH" for x in findings) else (
        "MEDIUM" if any(x["severity"] == "MEDIUM" for x in findings) else (
            "LOW" if findings else "CLEAN"))
    if any(x["code"] == "R001" for x in findings):
        checklist.append("Verify every sensitive-path change with the code owner before merging")
    if any(x["code"] == "R005" for x in findings):
        checklist.append("Confirm dangerous literals are intentional, not leaked credentials or unsafe sinks")
    if any(x["code"] == "R003" for x in findings):
        checklist.append("Check that deleted logic has a replacement and no callers are left dangling")
    if any(x["code"] == "R008" for x in findings):
        checklist.append("Add or update tests covering the new behavior")
    if not checklist:
        checklist.append("Spot-check hunk context and confirm the change matches the stated intent")
    summary = dict(files=len(files), additions=total_add, deletions=total_del,
                   risk_score=score, level=level)
    return findings, checklist, summary


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("diff", nargs="?", help="Unified diff file, or '-' for stdin")
    ap.add_argument("--stdin", action="store_true", help="Read diff from stdin")
    ap.add_argument("--max-lines", type=int, default=400, help="Per-file change threshold (default 400)")
    ap.add_argument("--json", action="store_true", help="Emit structured JSON report")
    args = ap.parse_args()
    if args.max_lines < 1:
        print("error: --max-lines must be positive", file=sys.stderr)
        return 2
    try:
        if args.stdin or args.diff == "-":
            text = sys.stdin.read()
        elif args.diff:
            text = Path(args.diff).read_text(encoding="utf-8", errors="replace")
        else:
            print("error: provide a diff file, '-' or --stdin", file=sys.stderr)
            return 2
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    files = parse_diff(text)
    if not files:
        print("error: no 'diff --git' header found in input", file=sys.stderr)
        return 2
    findings, checklist, summary = audit(files, args.max_lines)
    report = dict(summary=summary, files=[{k: v for k, v in f.items() if k != "codes"}
                                          | {"codes": sorted(set(f["codes"]))} for f in files],
                  findings=findings, checklist=checklist)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Code review risk: {summary['level']} (score {summary['risk_score']}, "
              f"{summary['files']} files, +{summary['additions']}/-{summary['deletions']})")
        for f in findings:
            print(f"  [{f['severity']}] {f['code']} {f['path']}: {f['message']}")
        print("Review checklist:")
        for c in checklist:
            print(f"  - {c}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
