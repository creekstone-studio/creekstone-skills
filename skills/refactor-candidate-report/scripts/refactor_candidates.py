#!/usr/bin/env python3
"""Rank source files that look like refactoring candidates.

Scans a directory offline, measures size, longest function, parameter
count, branch density and TODO markers for Python and JavaScript/TypeScript
files, then prints a ranked list. No AST library required.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".mypy_cache",
             ".pytest_cache", "coverage", ".next", "vendor", "target"}
PY_DEF = re.compile(r"^(\s*)(?:async\s+)?def\s+(\w+)\s*\(([^)]*)\)")
JS_DEF = re.compile(r"^(\s*)(?:export\s+)?(?:async\s+)?function\s+(\w+)\s*\(([^)]*)\)")
JS_ARROW = re.compile(r"^(\s*)(?:export\s+)?(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\(([^)]*)\)\s*=>")
BRANCH_RE = re.compile(r"\b(if|elif|else\s+if|for|while|except|catch|case)\b")
TODO_RE = re.compile(r"\b(TODO|FIXME|HACK)\b")


def count_params(argstr):
    inner = argstr.strip()
    if not inner:
        return 0
    depth, parts, cur = 0, [], ""
    for ch in inner:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur)
    out = []
    for p in parts:
        p = p.split("=")[0].split(":")[0].strip().lstrip("*&")
        if not p or p in ("self", "cls"):
            continue
        out.append(p)
    return len(out)


def code_lines(lines):
    n = 0
    for l in lines:
        s = l.strip()
        if not s or s.startswith(("#", "//", "*", "/*", "*/")):
            continue
        n += 1
    return n


def py_functions(lines):
    funcs = []
    for i, line in enumerate(lines):
        m = PY_DEF.match(line)
        if not m:
            continue
        indent = len(m.group(1))
        length = 1
        for j in range(i + 1, len(lines)):
            s = lines[j]
            if s.strip() and len(s) - len(s.lstrip()) <= indent and not s.lstrip().startswith((")", "]", "}", "else", "elif", "except", "finally")):
                if s.lstrip().startswith(("elif", "else", "except", "finally")):
                    length += 1
                    continue
                break
            length += 1
        funcs.append({"name": m.group(2), "line": i + 1, "length": length, "params": count_params(m.group(3))})
    return funcs


def js_functions(lines):
    funcs = []
    for i, line in enumerate(lines):
        m = JS_DEF.match(line) or JS_ARROW.match(line)
        if not m:
            continue
        depth, started, length = 0, False, 0
        for j in range(i, len(lines)):
            depth += lines[j].count("{") - lines[j].count("}")
            if "{" in lines[j]:
                started = True
            length += 1
            if started and depth <= 0:
                break
            if j - i > 1200:
                break
        funcs.append({"name": m.group(2), "line": i + 1, "length": length, "params": count_params(m.group(3))})
    return funcs


def measure(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    funcs = py_functions(lines) if path.suffix == ".py" else js_functions(lines)
    longest = max(funcs, key=lambda f: f["length"]) if funcs else None
    max_params = max((f["params"] for f in funcs), default=0)
    branches = sum(1 for l in lines if BRANCH_RE.search(l))
    todos = sum(1 for l in lines if TODO_RE.search(l))
    cl = code_lines(lines)
    score = cl + 3 * (longest["length"] if longest else 0) + 2 * branches + 5 * todos + 4 * max_params
    return {"path": str(path), "lines": len(lines), "code_lines": cl, "functions": len(funcs),
            "longest_function": longest["name"] if longest else None,
            "longest_function_lines": longest["length"] if longest else 0,
            "max_params": max_params, "branches": branches, "todos": todos, "score": score}


def main():
    ap = argparse.ArgumentParser(description="Rank refactoring candidates in a source tree.")
    ap.add_argument("root", nargs="?", default=".", help="directory to scan (default current directory)")
    ap.add_argument("--ext", default=".py,.js,.ts,.jsx,.tsx", help="comma-separated extensions")
    ap.add_argument("--top", type=int, default=10, help="how many candidates to print (default 10)")
    ap.add_argument("--threshold", type=int, default=120, help="exit 1 when the top score reaches this (default 120)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    root = Path(a.root)
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        sys.exit(2)
    exts = {e if e.startswith(".") else "." + e for e in a.ext.split(",") if e.strip()}
    files = []
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.is_file() and p.suffix in exts:
            try:
                if p.stat().st_size > 512_000:
                    continue
            except OSError:
                continue
            files.append(p)
    if not files:
        print(f"error: no source files with extensions {sorted(exts)} under {root}", file=sys.stderr)
        sys.exit(2)
    rows = [measure(p) for p in files]
    rows.sort(key=lambda r: (-r["score"], r["path"]))
    shown = rows[:a.top]
    flagged = shown[0]["score"] >= a.threshold if shown else False
    if a.json:
        print(json.dumps({"root": str(root), "files_scanned": len(files), "threshold": a.threshold,
                          "candidates": shown}, indent=2))
    else:
        print(f"scanned {len(files)} file(s); top {len(shown)} by refactor score (threshold {a.threshold})")
        print(f"{'score':>5}  {'lines':>5}  {'longest':>7}  {'maxP':>4}  {'branch':>6}  {'todo':>4}  path")
        for r in shown:
            print(f"{r['score']:>5}  {r['lines']:>5}  {r['longest_function_lines']:>7}  {r['max_params']:>4}  "
                  f"{r['branches']:>6}  {r['todos']:>4}  {r['path']}")
    sys.exit(1 if flagged else 0)


if __name__ == "__main__":
    main()
