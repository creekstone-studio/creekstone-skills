#!/usr/bin/env python3
"""Generate pytest test-case skeletons from Python source AST (offline, read-only)."""
import argparse
import ast
import json
import sys
from pathlib import Path


def complexity(node):
    score = 1
    for child in ast.walk(node):
        if isinstance(child, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.With, ast.IfExp)):
            score += 1
        elif isinstance(child, ast.BoolOp):
            score += len(child.values) - 1
    return score


def cases_for(fn):
    cases = ["nominal"]
    args = [a.arg for a in fn.args.args]
    ann = {a.arg: ast.unparse(a.annotation) for a in fn.args.args if a.annotation}
    for name in args:
        t = ann.get(name, "").lower()
        if "str" in t or name in ("text", "name", "path", "s"):
            cases.append(f"{name}_empty_string")
        if "list" in t or "seq" in t or name in ("items", "rows", "data", "values"):
            cases.append(f"{name}_empty_collection")
        if "int" in t or "float" in t or "number" in t:
            cases.append(f"{name}_zero_and_negative")
        if name in ("value", "item", "payload", "obj"):
            cases.append(f"{name}_none")
    if any(isinstance(n, (ast.Try, ast.Raise)) for n in ast.walk(fn)):
        cases.append("invalid_input_raises")
    return list(dict.fromkeys(cases))


def extract(path):
    src = path.read_text(encoding="utf-8")
    tree = ast.parse(src, filename=str(path))
    out = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
            out.append(dict(name=node.name, line=node.lineno,
                            args=[a.arg for a in node.args.args],
                            returns=ast.unparse(node.returns) if node.returns else None,
                            complexity=complexity(node), cases=cases_for(node), kind="function"))
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and not item.name.startswith("_"):
                    out.append(dict(name=f"{node.name}.{item.name}", line=item.lineno,
                                    args=[a.arg for a in item.args.args],
                                    returns=ast.unparse(item.returns) if item.returns else None,
                                    complexity=complexity(item), cases=cases_for(item), kind="method"))
    return out


def render_pytest(module, funcs):
    lines = ["# Auto-generated skeleton by tdd-test-scaffold; fill in assertions before running.",
             "import pytest", f"import {module}", ""]
    for f in funcs:
        for case in f["cases"]:
            tag = f["name"].replace(".", "_")
            lines.append(f"# TODO({case}): {f['name']} complexity={f['complexity']}")
            lines.append(f"def test_{tag}_{case}():")
            lines.append(f"    # Arrange inputs for {', '.join(f['args']) or 'no arguments'}")
            lines.append(f"    # assert {module}.{f['name']}(...) == <expected>")
            lines.append("    pytest.skip('fill in assertion')")
            lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", nargs="?", help="Python source file, or '-' for stdin")
    ap.add_argument("--stdin", action="store_true", help="Read source from stdin")
    ap.add_argument("--module", default="module_under_test", help="Module name used in generated imports")
    ap.add_argument("--max-complexity", type=int, default=4)
    ap.add_argument("--json", action="store_true", help="Emit structured JSON report")
    args = ap.parse_args()
    if args.stdin or args.source == "-":
        src = sys.stdin.read()
        label = "<stdin>"
    elif args.source:
        p = Path(args.source)
        try:
            src = p.read_text(encoding="utf-8")
        except OSError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        label = p.stem
    else:
        print("error: provide a Python file, '-' or --stdin", file=sys.stderr)
        return 2
    try:
        tree = ast.parse(src, filename=label)
    except SyntaxError as e:
        print(f"error: syntax error: {e}", file=sys.stderr)
        return 2
    funcs = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
            funcs.append(dict(name=node.name, line=node.lineno,
                              args=[a.arg for a in node.args.args],
                              returns=ast.unparse(node.returns) if node.returns else None,
                              complexity=complexity(node), cases=cases_for(node), kind="function"))
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and not item.name.startswith("_"):
                    funcs.append(dict(name=f"{node.name}.{item.name}", line=item.lineno,
                                      args=[a.arg for a in item.args.args],
                                      returns=ast.unparse(item.returns) if item.returns else None,
                                      complexity=complexity(item), cases=cases_for(item), kind="method"))
    complex_funcs = [f["name"] for f in funcs if f["complexity"] > args.max_complexity]
    report = dict(source=label, module=args.module, public_callables=len(funcs),
                  suggested_cases=sum(len(f["cases"]) for f in funcs),
                  complex_callables=complex_funcs, functions=funcs,
                  skeleton=render_pytest(args.module, funcs))
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(report["skeleton"], end="")
    return 1 if complex_funcs else 0


if __name__ == "__main__":
    sys.exit(main())
