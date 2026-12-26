#!/usr/bin/env python3
"""Audit a .pre-commit-config.yaml for unpinned hooks and missing fields.

Written as a tolerant line parser so no YAML library is needed: tracks
each `- repo:` block, its `rev:`, and every `- id:` hook with its
language and stages. Flags floating revs, missing rev or hook id,
local hooks without a language, duplicate ids and missing baseline hooks.
"""
import argparse
import json
import re
import sys
from pathlib import Path

BASELINE = {"trailing-whitespace", "end-of-file-fixer", "check-yaml"}
FLOATING = {"main", "master", "HEAD", "head", "dev", "develop", ""}


def norm(s):
    return s.strip().strip("'\"").strip()


def parse(text):
    repos, cur, hook, in_hooks = [], None, None, False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        stripped = line.strip()
        indent = len(line) - len(line.lstrip())
        if re.match(r"^-?\s*repos:", stripped):
            in_hooks = False
            continue
        m = re.match(r"^(-?)\s*repo:\s*(.+)$", stripped)
        if m:
            cur = {"repo": norm(m.group(2)), "rev": None, "hooks": [], "line": 0}
            repos.append(cur)
            hook, in_hooks = None, False
            continue
        if cur is None:
            continue
        if re.match(r"^-?\s*hooks:", stripped):
            in_hooks = True
            continue
        m = re.match(r"^rev:\s*(.+)$", stripped)
        if m and cur["rev"] is None:
            cur["rev"] = norm(m.group(1))
            continue
        m = re.match(r"^-?\s*id:\s*(.+)$", stripped)
        if m:
            hook = {"id": norm(m.group(1)), "language": None, "stages": None}
            cur["hooks"].append(hook)
            continue
        if hook is not None:
            m = re.match(r"^language:\s*(.+)$", stripped)
            if m and hook["language"] is None:
                hook["language"] = norm(m.group(1))
                continue
            m = re.match(r"^stages:\s*(.+)$", stripped)
            if m and hook["stages"] is None:
                hook["stages"] = norm(m.group(1))
                continue
    return repos


def audit(repos):
    findings, seen = [], {}

    def add(rule, sev, target, msg):
        findings.append({"rule": rule, "severity": sev, "target": target, "message": msg})

    total_hooks = 0
    for r in repos:
        repo, rev = r["repo"], r["rev"]
        if repo.startswith("local"):
            pass
        if rev is None:
            add("P002", "HIGH", repo, "repo has no rev: hook version is undefined")
        elif rev.lower() in FLOATING or re.search(r"[~^]", rev) or re.match(r"^(main|master|HEAD)\b", rev, re.I):
            add("P001", "HIGH", repo, f"floating rev '{rev}': pin to a tag or commit SHA")
        if not r["hooks"]:
            add("P003", "MEDIUM", repo, "repo block declares no hook id")
        local = repo in ("local", "meta")
        for h in r["hooks"]:
            total_hooks += 1
            if local and h["language"] is None:
                add("P004", "MEDIUM", f"{repo}:{h['id']}", "local hook has no language")
            if h["id"] in seen:
                add("P005", "LOW", h["id"], f"duplicate hook id (first declared in {seen[h['id']]})")
            else:
                seen[h["id"]] = repo
    missing = sorted(BASELINE - set(seen))
    for h in missing:
        add("P006", "LOW", "baseline", f"recommended hook not configured: {h}")
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["rule"], f["target"]))
    return findings, {"repos": len(repos), "hooks": total_hooks}


def main():
    ap = argparse.ArgumentParser(description="Audit .pre-commit-config.yaml.")
    ap.add_argument("config", nargs="?", default=".pre-commit-config.yaml", help="path to the config file")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        text = Path(a.config).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        print(f"error: cannot read {a.config}: {e}", file=sys.stderr)
        sys.exit(2)
    repos = parse(text)
    if not repos:
        print("error: no '- repo:' entries found; not a pre-commit config?", file=sys.stderr)
        sys.exit(2)
    findings, meta = audit(repos)
    if a.json:
        print(json.dumps({"summary": meta, "repos": [{"repo": r["repo"], "rev": r["rev"],
                          "hooks": [h["id"] for h in r["hooks"]]} for r in repos],
                          "findings": findings}, indent=2))
    else:
        print(f"repos: {meta['repos']}  hooks: {meta['hooks']}  findings: {len(findings)}")
        for f in findings:
            print(f"[{f['rule']}] {f['severity']:<6} {f['target']}: {f['message']}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
