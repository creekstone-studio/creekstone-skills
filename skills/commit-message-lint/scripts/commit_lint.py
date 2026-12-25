#!/usr/bin/env python3
"""commit-message-lint: Conventional Commits validator for files or git log output."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

TYPES = {"feat", "fix", "docs", "style", "refactor", "perf", "test", "build", "ci", "chore", "revert"}
HEAD_RE = re.compile(r"^(?P<type>[a-zA-Z]+)(?:\((?P<scope>[^)]+)\))?(?P<bang>!)?:\s*(?P<subject>.*)$")


def lint_message(msg, label):
    findings = []
    lines = [l.rstrip("\r") for l in msg.strip().splitlines()]
    subject = lines[0] if lines else ""
    m = HEAD_RE.match(subject)
    if not m:
        findings.append(dict(code="C001", severity="HIGH", message="missing Conventional Commits header 'type: subject'"))
        head = {"type": None, "scope": None, "breaking": False}
    else:
        head = {
            "type": m.group("type"),
            "scope": m.group("scope"),
            "breaking": bool(m.group("bang")),
        }
        if head["type"].lower() not in TYPES:
            findings.append(dict(code="C002", severity="HIGH",
                                 message=f"unknown commit type {head['type']!r}"))
        subj = m.group("subject").strip()
        if not subj:
            findings.append(dict(code="C004", severity="HIGH", message="empty subject"))
        elif len(subject) > 72:
            findings.append(dict(code="C004", severity="MEDIUM",
                                 message=f"header length {len(subject)} > 72"))
        if subj and (subj[0].isupper() or subj.endswith(".")):
            findings.append(dict(code="C005", severity="LOW",
                                 message="subject should be lowercase and omit a trailing period"))
        if head["breaking"]:
            findings.append(dict(code="C006", severity="INFO", message="breaking change flagged with '!'"))
    for i, line in enumerate(lines[2:], start=3):
        if len(line) > 100:
            findings.append(dict(code="C007", severity="LOW",
                                 message=f"body line {i} longer than 100 characters"))
        if line.startswith("BREAKING CHANGE:"):
            findings.append(dict(code="C006", severity="INFO", message="BREAKING CHANGE footer present"))
            head["breaking"] = True
    return {"label": label, "header": head, "subject": subject, "findings": findings}


def parse_git_log(text):
    """Parse 'git log --format=%H%x1f%s%x1f%b%x1e' records."""
    out = []
    for block in text.split("\x1e"):
        block = block.strip("\n")
        if not block.strip():
            continue
        parts = block.split("\x1f", 2)
        sha = parts[0].strip()[:12] if parts else "?"
        if len(parts) >= 3:
            msg = (parts[1].strip() + "\n\n" + parts[2].strip()).strip()
        elif len(parts) == 2:
            msg = parts[1].strip()
        else:
            msg = block
        out.append((sha, msg))
    return out


def main():
    ap = argparse.ArgumentParser(description="Lint Conventional Commits messages from files or git log.")
    ap.add_argument("source", nargs="?", help="message file, or '-' for stdin / git log format")
    ap.add_argument("--git-log", type=int, metavar="N", help="read the last N commits from the current git repo")
    ap.add_argument("--json", action="store_true", help="emit structured JSON")
    args = ap.parse_args()

    if args.git_log is not None:
        if args.git_log < 1:
            print("error: --git-log requires a positive integer", file=sys.stderr)
            return 2
        try:
            p = subprocess.run(
                ["git", "log", f"-n{args.git_log}", "--format=%H%x1f%s%x1f%b%x1e"],
                capture_output=True, text=True, check=True)
        except (OSError, subprocess.CalledProcessError) as e:
            print(f"error: git log failed: {e}", file=sys.stderr)
            return 2
        entries = parse_git_log(p.stdout)
    else:
        if args.source is None:
            print("error: provide a source file, '-', or --git-log N", file=sys.stderr)
            return 2
        try:
            text = sys.stdin.read() if args.source == "-" else Path(args.source).read_text(encoding="utf-8")
        except OSError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        if "\x1e" in text:
            entries = parse_git_log(text)
        else:
            entries = [("message", text)]

    results = [lint_message(msg, label) for label, msg in entries]
    all_findings = [f for r in results for f in r["findings"]]
    if args.json:
        print(json.dumps({"count": len(results), "results": results, "findings": all_findings},
                         ensure_ascii=False, indent=2))
    else:
        for r in results:
            print(f"{r['label']}: {r['subject'][:80]}")
            for f in r["findings"]:
                print(f"  [{f['code']}] {f['message']}")
        if not all_findings:
            print("no findings")
    return 0 if not any(f["severity"] == "HIGH" for f in all_findings) else 1


if __name__ == "__main__":
    sys.exit(main())
