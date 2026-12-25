#!/usr/bin/env python3
"""SKILL.md linter: checks frontmatter, naming, version and body conventions.

Usage:
  python3 lint_skill.py <path...> [--json] [--strict] [--min-words 50]
Exit codes: 0 = no FAIL findings, 1 = FAIL findings, 2 = usage error.
"""
import argparse
import json
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")
PLACEHOLDER_RE = re.compile(r"\b(TODO|TBD|FIXME|XXX)\b|\[placeholder\]|\{\{[^}]+\}\}", re.I)


def parse_frontmatter(text):
    if not text.startswith("---"):
        return None, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None, text
    fm, cur = {}, None
    for line in parts[1].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if re.match(r"^\s+-\s+", line) or re.match(r"^-\s+", line):
            if cur:
                fm.setdefault(cur, []).append(line.strip()[1:].strip().strip("\"'"))
            continue
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            cur = m.group(1)
            val = m.group(2).strip()
            if val == "":
                fm[cur] = []
            elif val.startswith("[") and val.endswith("]"):
                fm[cur] = [x.strip().strip("\"'") for x in val[1:-1].split(",") if x.strip()]
            else:
                fm[cur] = val.strip("\"'")
    return fm, parts[2]


def lint_one(path, min_words=50, require_name_match=True):
    findings = []

    def add(level, code, msg):
        findings.append({"level": level, "code": code, "message": msg})

    md = Path(path)
    if md.is_dir():
        md = md / "SKILL.md"
    if not md.exists():
        add("FAIL", "F000", f"file not found: {md}")
        return findings, md
    text = md.read_text(encoding="utf-8", errors="replace")
    fm, body = parse_frontmatter(text)
    if fm is None:
        add("FAIL", "F001", "missing YAML frontmatter delimited by --- lines")
        return findings, md

    name = str(fm.get("name") or "").strip()
    if not name:
        add("FAIL", "F002", "frontmatter.name is missing")
    elif not NAME_RE.match(name) or not (2 <= len(name) <= 64):
        add("FAIL", "F003", f"name {name!r} must be kebab-case, 2-64 chars")
    elif require_name_match and md.name == "SKILL.md" and md.parent.name != "skills" and md.parent.name != name:
        add("FAIL", "F004", f"name {name!r} does not match directory {md.parent.name!r}")

    desc = str(fm.get("description") or "").strip()
    if not desc:
        add("FAIL", "F005", "frontmatter.description is missing")
    elif len(desc) < 40:
        add("FAIL", "F006", f"description too short ({len(desc)} chars, need >=40)")
    elif not re.search(r"\b(use when|trigger|when the user|before|check|lint|scan|audit|generate|diff|compare|find|explain|write|turn|validate|review)\b", desc, re.I):
        add("WARN", "W001", "description does not say when to use the skill")

    if "version" in fm:
        ver = str(fm.get("version") or "")
        if not SEMVER_RE.match(ver):
            add("FAIL", "F007", f"version {ver!r} is not SemVer (x.y.z)")

    words = len(re.findall(r"[A-Za-z]{2,}", body))
    if words < min_words:
        add("FAIL", "F008", f"body has {words} English words, need >={min_words}")
    if not re.search(r"^#\s+\S+", body, re.M):
        add("WARN", "W002", "no H1 title in body")
    if "```" not in body:
        add("WARN", "W003", "no fenced code block (usage example) in body")
    prose = text
    if re.match(r"^---", prose):
        parts = prose.split("---", 2)
        prose = parts[2] if len(parts) > 2 else prose
    prose = re.sub(r"```.*?```", "", prose, flags=re.S)
    prose = re.sub(r"`[^`\n]*`", "", prose)
    for m in PLACEHOLDER_RE.finditer(prose):
        add("WARN", "W004", f"placeholder text found: {m.group(0)!r}")
        break
    if isinstance(fm.get("examples_en"), list) and len(fm["examples_en"]) < 2:
        add("WARN", "W005", "examples_en has fewer than 2 entries")
    return findings, md


def main():
    ap = argparse.ArgumentParser(description="Lint one or more SKILL.md files.")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="treat WARN as failure")
    ap.add_argument("--min-words", type=int, default=50)
    args = ap.parse_args()

    paths = []
    for p in args.paths:
        pp = Path(p)
        if pp.is_dir():
            paths.extend(sorted(pp.rglob("SKILL.md")))
        else:
            paths.append(pp)
    if not paths:
        print("no SKILL.md found", file=sys.stderr)
        return 2

    report = {}
    bad = 0
    for p in paths:
        findings, md = lint_one(p, args.min_words)
        fails = sum(1 for f in findings if f["level"] == "FAIL")
        warns = sum(1 for f in findings if f["level"] == "WARN")
        report[str(md)] = {"fails": fails, "warnings": warns, "findings": findings}
        if fails or (args.strict and warns):
            bad += 1

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for path, r in report.items():
            status = "PASS" if r["fails"] == 0 else "FAIL"
            print(f"{status} {path} (fails={r['fails']}, warnings={r['warnings']})")
            for f in r["findings"]:
                print(f"  [{f['level']}] {f['code']} {f['message']}")
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # pragma: no cover
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
