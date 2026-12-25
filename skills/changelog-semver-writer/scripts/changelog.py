#!/usr/bin/env python3
"""Generate a CHANGELOG section and a semver bump suggestion from git history.

Usage:
  python3 changelog.py [--repo PATH] [--from TAG] [--to REF] [--out FILE] [--json]
Exit codes: 0 = ok, 1 = no commits in range, 2 = usage/git error.
"""
import argparse
import json
import re
import subprocess
import sys
from collections import OrderedDict
from pathlib import Path

CONV_RE = re.compile(r"^(?P<type>[a-zA-Z]+)(?:\((?P<scope>[^)]+)\))?(?P<bang>!)?:\s*(?P<subject>.+)$")
GROUPS = {
    "feat": "Added",
    "fix": "Fixed",
    "perf": "Performance",
    "refactor": "Changed",
    "docs": "Docs",
    "style": "Style",
    "test": "Tests",
    "build": "Build",
    "ci": "CI",
    "chore": "Chores",
    "revert": "Reverted",
}


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)


def last_tag(repo, ref):
    r = git(repo, "describe", "--tags", "--abbrev=0", ref)
    if r.returncode == 0:
        return r.stdout.strip()
    r = git(repo, "rev-list", "--max-parents=0", "HEAD")
    if r.returncode == 0 and r.stdout.strip():
        return r.stdout.splitlines()[0]  # first commit as implicit base; range below uses ^ only if tag
    return ""


def bump(old_ver, commits):
    major = any(c["type"] in ("feat", "fix", "perf", "refactor") and c["breaking"] for c in commits)
    if major:
        return "major"
    feat = any(c["type"] == "feat" for c in commits)
    if old_ver in (None, "") and not commits:
        return "none"
    return "minor" if feat else "patch"


def next_version(ver, level):
    if not ver:
        return "0.1.0"
    m = re.match(r"^(\d+)\.(\d+)\.(\d+)", ver)
    if not m:
        return "0.1.0"
    a, b, c = map(int, m.groups())
    if level == "major":
        return f"{a + 1}.0.0"
    if level == "minor":
        return f"{a}.{b + 1}.0"
    return f"{a}.{b}.{c + 1}"


def parse_commit(sha, subject, body):
    m = CONV_RE.match(subject.strip())
    ctype = m.group("type").lower() if m else "other"
    scope = (m.group("scope") if m else None) or ""
    bang = bool(m.group("bang")) if m else False
    text = m.group("subject").strip() if m else subject.strip()
    breaking = bang or "BREAKING CHANGE" in body or "BREAKING-CHANGE" in body
    return {"sha": sha[:7], "type": ctype, "scope": scope, "subject": text, "breaking": breaking}


def render_section(commits, next_ver, date_str):
    lines = [f"## [{next_ver}] - {date_str}"]
    breaking = [c for c in commits if c["breaking"]]
    if breaking:
        lines += ["", "### Breaking", ""]
        lines += [f"- **{c['scope'] or c['type']}**: {c['subject']} ({c['sha']})" for c in breaking]
    grouped = OrderedDict()
    for c in commits:
        if c["breaking"]:
            continue
        grouped.setdefault(GROUPS.get(c["type"], "Other"), []).append(c)
    for title, items in grouped.items():
        lines += ["", f"### {title}", ""]
        for c in items:
            scope = f"**{c['scope']}**: " if c["scope"] else ""
            lines.append(f"- {scope}{c['subject']} ({c['sha']})")
    return "\n".join(lines).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser(description="Changelog + semver bump from conventional commits.")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--from", dest="frm", default="")
    ap.add_argument("--to", default="HEAD")
    ap.add_argument("--out", default="")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    repo = Path(args.repo)
    if not (repo / ".git").exists() and git(repo, "rev-parse", "--git-dir").returncode != 0:
        print(f"error: not a git repository: {repo}", file=sys.stderr)
        return 2

    base = args.frm or last_tag(repo, args.to)
    rng = f"{base}..{args.to}" if base else args.to
    if base:
        tag_ver = base.lstrip("v")
        if not re.match(r"\d+\.\d+", tag_ver):
            tag_ver = ""
    else:
        tag_ver = ""

    r = git(repo, "log", rng, "--pretty=format:%H%x1f%s%x1f%b%x1e")
    if r.returncode != 0:
        print(r.stderr.strip() or "error: git log failed", file=sys.stderr)
        return 2
    commits = []
    for chunk in r.stdout.split("\x1e"):
        chunk = chunk.strip("\n")
        if not chunk:
            continue
        parts = chunk.split("\x1f")
        if len(parts) < 2:
            continue
        body = parts[2] if len(parts) > 2 else ""
        commits.append(parse_commit(parts[0], parts[1], body))

    if not commits:
        out = {"from": base or None, "to": args.to, "commits": 0, "bump": "none", "next": tag_ver or None}
        print(json.dumps(out, indent=2) if args.json else "no commits in range; nothing to release")
        return 1

    level = bump(tag_ver, commits)
    nxt = next_version(tag_ver, level)
    date_str = git(repo, "log", "-1", "--format=%ad", "--date=short", args.to).stdout.strip() or "unreleased"
    section = render_section(commits, nxt, date_str)
    if args.out:
        out_p = Path(args.out)
        old = out_p.read_text(encoding="utf-8") if out_p.exists() else "# Changelog\n\n"
        if "[Unreleased]" in old and "## [" not in old.split("[Unreleased]")[0]:
            pass
        body = old.replace("# Changelog\n\n", "# Changelog\n\n" + section + "\n", 1) if old.startswith("# Changelog") else section + "\n" + old
        out_p.write_text(body, encoding="utf-8")

    result = {
        "from": base or None,
        "to": args.to,
        "current_version": tag_ver or None,
        "bump": level,
        "next_version": nxt,
        "commits": len(commits),
        "breaking": sum(1 for c in commits if c["breaking"]),
        "changelog": section,
        "written": args.out or None,
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"commits: {len(commits)} (breaking: {result['breaking']})")
        print(f"bump: {level} -> {nxt}")
        if not args.out:
            print()
            print(section)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
