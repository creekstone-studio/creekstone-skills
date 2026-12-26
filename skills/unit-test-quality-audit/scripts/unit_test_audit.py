#!/usr/bin/env python3
"""Spot low-quality unit tests by static inspection.

Scans Python and JavaScript/TypeScript test files for tests with no
assertion, assertion of `True` only, sleeps, unfiltered skips, duplicate
test names and empty test bodies. Offline, read-only, standard library.
"""
import argparse
import json
import re
import sys
from pathlib import Path

TEST_EXTS = {".py", ".js", ".ts", ".jsx", ".tsx", ".mjs", ".cjs"}
RULES = {
    "T001": ("HIGH", "test has no assertion"),
    "T002": ("MEDIUM", "test only asserts True"),
    "T003": ("LOW", "test calls sleep or setTimeout"),
    "T004": ("MEDIUM", "test is skipped without a reason"),
    "T005": ("MEDIUM", "duplicate test name in the same file"),
    "T006": ("MEDIUM", "test body is empty"),
}
PY_DEF = re.compile(r"^(\s*)(?:async\s+)?def\s+(test\w*)\s*\(")
JS_TEST = re.compile(r"^(\s*)(?:it|test)\s*\(\s*(['\"`])(.+?)\2")
PY_ASSERT = re.compile(r"\bassert\b|\bself\.assert\w+|\bpytest\.raises\b|\bassertRaises\b")
JS_ASSERT = re.compile(r"\bexpect\s*\(|\bassert\b|\bassert\.\w+|\bshould\b|\.to(?:Be|Equal|Throw|Have|Match|Contain)")
SLEEP_RE = re.compile(r"\btime\.sleep\s*\(|\bsleep\s*\(|\bsetTimeout\s*\(|\bawait new Promise\b")
SKIP_RE = re.compile(r"@pytest\.mark\.skip\b|\bpytest\.mark\.skip\w*\b|\bunittest\.skip\w*\b|\b(?:it|test|describe)\.skip\s*\(|\b(?:xit|xtest)\s*\(|\bpytest\.skip\s*\(|\bskipTest\b")
TRUE_ONLY = re.compile(r"^\s*(?:assert\s+True|expect\s*\(\s*true\s*\)|expect\s*\(\s*1\s*\)\.toBe(?:Truthy)?\s*\(\s*\))\s*(?:#.*)?$")


def py_blocks(lines):
    out = []
    i = 0
    while i < len(lines):
        m = PY_DEF.match(lines[i])
        if not m:
            i += 1
            continue
        indent = len(m.group(1))
        start = i
        while start > 0 and lines[start - 1].strip().startswith("@"):
            start -= 1
        j = i + 1
        while j < len(lines):
            s = lines[j]
            if s.strip() and len(s) - len(s.lstrip()) <= indent and not s.lstrip().startswith((")", "]", "}")):
                break
            j += 1
        out.append({"name": m.group(2), "line": start + 1, "lines": lines[start:j]})
        i = j
    return out


def js_blocks(lines):
    out = []
    i = 0
    while i < len(lines):
        m = JS_TEST.match(lines[i])
        if not m:
            i += 1
            continue
        indent = len(m.group(1))
        start = i
        j = i + 1
        while j < len(lines):
            if re.match(r"^\s*\}\)\s*;?\s*$", lines[j]) and len(lines[j]) - len(lines[j].lstrip()) <= indent:
                j += 1
                break
            nxt = JS_TEST.match(lines[j])
            if nxt and len(nxt.group(1)) <= indent:
                break
            j += 1
        out.append({"name": m.group(3), "line": start + 1, "lines": lines[start:j]})
        i = j
    return out


def audit_file(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    is_py = path.suffix == ".py"
    blocks = py_blocks(lines) if is_py else js_blocks(lines)
    assert_re = PY_ASSERT if is_py else JS_ASSERT
    findings, seen_names = [], {}
    def add(rule, line, test, msg):
        findings.append({"rule": rule, "severity": RULES[rule][0], "file": str(path), "line": line,
                         "test": test, "message": msg})
    for b in blocks:
        name, ln, bl = b["name"], b["line"], b["lines"]
        body = [l for l in bl if not l.strip().startswith(("def ", "it(", "test(", "@", "//", "#"))]
        body_text = "\n".join(bl[1:])
        if name in seen_names:
            add("T005", ln, name, f"duplicate test name (first on line {seen_names[name]})")
        else:
            seen_names[name] = ln
        asserts = [l for l in bl if assert_re.search(l) and not l.strip().startswith(("def ", "//", "#"))]
        if not asserts:
            add("T001", ln, name, "no assertion in test body")
        elif all(TRUE_ONLY.match(l) for l in asserts):
            add("T002", ln, name, "assertions are all trivially true")
        if SLEEP_RE.search(body_text):
            add("T003", ln, name, "sleep/setTimeout found in test")
        for off, l in enumerate(bl):
            if SKIP_RE.search(l):
                if not re.search(r"reason\s*=|skip\w*\s*\(\s*['\"]", l):
                    add("T004", ln + off, name, "skip decorator/call without reason")
                break
        meaningful = [l for l in bl[1:] if l.strip() and not l.strip().startswith(("#", "//"))]
        if not meaningful or all(re.fullmatch(r"\s*(pass|\.\.\.|\{\s*\}|return)\s*", l) for l in meaningful):
            add("T006", ln, name, "empty test body")
    return findings


def main():
    ap = argparse.ArgumentParser(description="Audit Python/JS test files for weak tests.")
    ap.add_argument("paths", nargs="+", help="test files or directories")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    files = []
    for p in map(Path, a.paths):
        if p.is_dir():
            files += [x for x in sorted(p.rglob("*")) if x.is_file() and x.suffix in TEST_EXTS
                      and any(t in x.name.lower() for t in ("test", "spec"))]
        elif p.is_file():
            files.append(p)
        else:
            print(f"error: no such path: {p}", file=sys.stderr)
            sys.exit(2)
    if not files:
        print("error: no test files found", file=sys.stderr)
        sys.exit(2)
    findings, tests = [], 0
    for f in files:
        fs = audit_file(f)
        findings.extend(fs)
    # count tests by scanning again cheaply
    for f in files:
        lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        tests += sum(1 for l in lines if PY_DEF.match(l) or JS_TEST.match(l))
    if a.json:
        print(json.dumps({"files": len(files), "tests": tests, "findings": findings}, indent=2))
    else:
        print(f"files: {len(files)}  tests: {tests}  findings: {len(findings)}")
        for x in findings:
            print(f"[{x['rule']}] {x['severity']:<6} {x['file']}:{x['line']} {x['test']}: {x['message']}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
