#!/usr/bin/env python3
"""Find unreferenced top-level definitions in a Python file or package via AST.

Read-only, offline, Python standard library only.
Exit codes: 0 no unused definitions, 1 findings, 2 usage/parse error.
"""
import argparse
import ast
import json
import sys
from pathlib import Path

DUNDER = {"__init__", "__main__", "__all__", "__file__", "__name__", "__doc__"}


def collect(paths, include_private=False):
    defs = {}      # name -> [(file, line, kind)]
    refs = set()
    for p in paths:
        try:
            tree = ast.parse(p.read_text(encoding="utf-8"))
        except (OSError, SyntaxError) as e:
            print(f"cannot parse {p}: {e}", file=sys.stderr)
            return None, None
        for node in tree.body:
            name = None
            kind = None
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                name, kind = node.name, "async function" if isinstance(node, ast.AsyncFunctionDef) else "function"
                if name == "main" or node.decorator_list and any(
                    isinstance(d, ast.Name) and d.id in ("main", "click.command", "app.route")
                    for d in node.decorator_list
                ):
                    refs.add(name)
            elif isinstance(node, ast.ClassDef):
                name, kind = node.name, "class"
            elif isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        defs.setdefault(t.id, []).append((str(p), t.lineno, "variable"))
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                defs.setdefault(node.target.id, []).append((str(p), node.target.lineno, "variable"))
            if name:
                defs.setdefault(name, []).append((str(p), node.lineno, kind))
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                refs.add(node.id)
            elif isinstance(node, ast.Attribute):
                refs.add(node.attr)
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                for word in node.value.replace(".", "_").split("_"):
                    if word in defs:
                        refs.add(word)
    unused = []
    for name, places in sorted(defs.items()):
        if name in refs or name in DUNDER:
            continue
        if not include_private and name.startswith("_"):
            continue
        for file, line, kind in places:
            unused.append({"name": name, "kind": kind, "file": file, "line": line})
    return defs, unused


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path", nargs="?", default=".", help="Python file or package directory")
    ap.add_argument("--include-private", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    p = Path(args.path)
    if p.is_file():
        files = [p] if p.suffix == ".py" else []
    elif p.is_dir():
        files = sorted(p.rglob("*.py"))
    else:
        print(f"not found: {p}", file=sys.stderr)
        return 2
    if not files:
        print(f"no .py files under {p}", file=sys.stderr)
        return 2
    defs, unused = collect(files, args.include_private)
    if defs is None:
        return 2
    out = {"files": len(files), "definitions": len(defs), "unused_count": len(unused), "unused": unused}
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"files={len(files)} definitions={len(defs)} unused={len(unused)}")
        for u in unused:
            print(f"  {u['file']}:{u['line']} [{u['kind']}] {u['name']}")
    return 1 if unused else 0


if __name__ == "__main__":
    sys.exit(main())
