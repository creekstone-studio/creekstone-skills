#!/usr/bin/env python3
"""Build a sanitized, read-only agent session handoff brief from a local repository."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".next", ".idea"}
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
TOKEN = re.compile(r"\b(?:ghp_|github_pat_|sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16})[A-Za-z0-9_-]*")
IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
TODO = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b")


def sanitize(text):
    text = TOKEN.sub("[REDACTED_TOKEN]", text)
    text = EMAIL.sub("[REDACTED_EMAIL]", text)
    text = IPV4.sub("[REDACTED_IP]", text)
    return text


def git(root, *args):
    try:
        p = subprocess.run(["git", "-c", "color.ui=false", *args], cwd=str(root),
                           capture_output=True, text=True, timeout=10)
        if p.returncode == 0:
            return p.stdout.rstrip("\n")
    except (OSError, subprocess.SubprocessError):
        pass
    return ""


def collect(root, max_files, max_todos):
    status = git(root, "status", "--porcelain")
    stat = git(root, "diff", "--stat")
    log = git(root, "log", "-5", "--oneline")
    branch = git(root, "branch", "--show-current").strip()
    changed = [line[3:] for line in status.splitlines() if len(line) > 3]
    files = []
    for p in root.rglob("*"):
        if any(part in SKIP for part in p.relative_to(root).parts):
            continue
        if p.is_file():
            files.append(str(p.relative_to(root)))
        if len(files) >= max_files * 4:
            break
    files = sorted(files)
    docs = [f for f in files if f.lower() in ("readme.md", "skill.md", "contributing.md", "makefile")]
    todos = []
    pats = ("*.py", "*.js", "*.ts", "*.md", "*.sh")
    for p in root.rglob("*"):
        if any(part in SKIP for part in p.relative_to(root).parts) or not p.is_file():
            continue
        if not any(p.match(pat) for pat in pats):
            continue
        try:
            for i, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if TODO.search(line):
                    todos.append(f"{p.relative_to(root)}:{i}: {sanitize(line.strip()[:120])}")
                    if len(todos) >= max_todos:
                        break
        except OSError:
            continue
        if len(todos) >= max_todos:
            break
    return dict(branch=branch, status=[sanitize(x) for x in status.splitlines() if x],
                changed=[sanitize(x) for x in changed], diff_stat=[sanitize(x) for x in stat.splitlines() if x],
                recent_commits=[sanitize(x) for x in log.splitlines() if x],
                top_files=files[:max_files], docs=docs, open_todos=todos, total_files=len(files))


def markdown(d):
    lines = ["# Session Handoff Brief", "", "## Repository state",
             f"- Branch: `{d['branch'] or '(detached or non-git)'}`",
             f"- Files scanned: {d['total_files']}",
             f"- Uncommitted entries: {len(d['changed'])}", ""]
    lines += ["## Working tree", "```" if d["status"] else "(clean or no git repository)"]
    lines += d["status"] if d["status"] else []
    lines += ["```", "", "## Recent commits"]
    lines += [f"- `{c}`" for c in d["recent_commits"]] or ["- (none)"]
    lines += ["", "## Entry documents"]
    lines += [f"- `{x}`" for x in d["docs"]] or ["- (none found)"]
    lines += ["", "## Open TODO / FIXME"]
    lines += [f"- {x}" for x in d["open_todos"]] or ["- (none)"]
    lines += ["", "## Next steps",
              "1. Review the uncommitted entries above and confirm the intended goal.",
              "2. Run the project's test and lint commands before continuing.",
              "3. Verify no credentials or personal identifiers were introduced."]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".", help="Repository root (default: current directory)")
    ap.add_argument("--max-files", type=int, default=40)
    ap.add_argument("--max-todos", type=int, default=20)
    ap.add_argument("--json", action="store_true", help="Emit structured JSON report")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    d = collect(root, max(1, args.max_files), max(0, args.max_todos))
    d["handoff_needed"] = bool(d["changed"] or d["open_todos"])
    d["checklist"] = [
        "Confirm the current goal and scope with the incoming agent",
        "Run existing verification commands and record the baseline",
        "Resolve open TODO/FIXME items or explicitly defer them",
    ]
    if args.json:
        print(json.dumps(d, indent=2))
    else:
        print(markdown(d), end="")
    return 1 if d["handoff_needed"] else 0


if __name__ == "__main__":
    sys.exit(main())
