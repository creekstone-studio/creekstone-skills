#!/usr/bin/env python3
"""python-api-surface: snapshot and diff the public Python API of a package using AST."""
import argparse
import ast
import json
import sys
from pathlib import Path


def sig(fn):
    a = fn.args
    pos = [x.arg for x in a.posonlyargs] + [x.arg for x in a.args]
    defaults = [None] * (len(pos) - len(a.defaults)) + [ast.unparse(d) for d in a.defaults]
    params = {name: default for name, default in zip(pos, defaults)}
    if a.vararg:
        params["*" + a.vararg.arg] = None
    for name, default in zip(a.kwonlyargs, a.kw_defaults):
        params[name] = ast.unparse(default) if default is not None else None
    if a.kwarg:
        params["**" + a.kwarg.arg] = None
    return {"params": params, "returns": ast.unparse(fn.returns) if fn.returns else None}


def extract(paths):
    api = {}
    for p in paths:
        files = sorted(p.rglob("*.py")) if p.is_dir() else [p]
        for f in files:
            try:
                tree = ast.parse(f.read_text(encoding="utf-8", errors="replace"), filename=str(f))
            except SyntaxError as e:
                print(f"syntax error in {f}: {e}", file=sys.stderr)
                return None
            prefix = f.stem if f.name == "__init__.py" else ""
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
                    api[f"{prefix}.{node.name}" if prefix else node.name] = {
                        "kind": "async_function" if isinstance(node, ast.AsyncFunctionDef) else "function",
                        **sig(node)}
                elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                    methods = {}
                    for item in node.body:
                        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and not item.name.startswith("_"):
                            methods[item.name] = sig(item)
                    api[f"{prefix}.{node.name}" if prefix else node.name] = {
                        "kind": "class", "methods": methods}
                elif isinstance(node, ast.Assign):
                    for t in node.targets:
                        if isinstance(t, ast.Name) and not t.id.startswith("_"):
                            api[f"{prefix}.{t.id}" if prefix else t.id] = {
                                "kind": "constant", "value": ast.unparse(node.value)[:80]}
    return api


def diff(old, new):
    findings = []
    for name, info in sorted(old.items()):
        if name not in new:
            findings.append(dict(code="A001", severity="HIGH", symbol=name,
                                 message=f"removed public symbol '{name}' ({info['kind']})"))
            continue
        cur = new[name]
        if info["kind"] != cur["kind"]:
            findings.append(dict(code="A002", severity="HIGH", symbol=name,
                                 message=f"kind changed for '{name}': {info['kind']} -> {cur['kind']}"))
            continue
        if info["kind"] == "class":
            for m, msig in info["methods"].items():
                if m not in cur["methods"]:
                    findings.append(dict(code="A003", severity="HIGH", symbol=f"{name}.{m}",
                                         message=f"removed public method '{name}.{m}'"))
                else:
                    findings.extend(diff_sig(f"{name}.{m}", msig, cur["methods"][m]))
        elif info["kind"] in ("function", "async_function"):
            findings.extend(diff_sig(name, info, cur))
    for name in sorted(set(new) - set(old)):
        findings.append(dict(code="A004", severity="INFO", symbol=name,
                             message=f"added public symbol '{name}'"))
    return findings


def diff_sig(name, old, new):
    out = []
    op, np = old["params"], new["params"]
    for p in op:
        if p not in np:
            out.append(dict(code="A005", severity="HIGH", symbol=name,
                            message=f"removed parameter '{p}' from '{name}'"))
    for p, d in np.items():
        if p in op:
            if d is None and op[p] is not None:
                out.append(dict(code="A006", severity="HIGH", symbol=name,
                                message=f"parameter '{p}' in '{name}' became required"))
            elif d != op[p] and d is not None and op[p] is not None:
                out.append(dict(code="A007", severity="MEDIUM", symbol=name,
                                message=f"default of '{p}' in '{name}' changed: {op[p]} -> {d}"))
        elif d is None and not p.startswith(("*", "**")):
            out.append(dict(code="A006", severity="HIGH", symbol=name,
                            message=f"new required parameter '{p}' in '{name}'"))
    return out


def main():
    ap = argparse.ArgumentParser(description="Snapshot or diff the public Python API")
    ap.add_argument("path", help="Python file or package directory")
    ap.add_argument("--against", help="baseline snapshot JSON or another source path")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    src = Path(args.path)
    if not src.exists():
        print(f"path not found: {src}", file=sys.stderr)
        return 2
    cur = extract([src])
    if cur is None:
        return 2
    if args.against:
        base = Path(args.against)
        if not base.exists():
            print(f"baseline not found: {base}", file=sys.stderr)
            return 2
        if base.suffix.lower() == ".json":
            try:
                old = json.loads(base.read_text(encoding="utf-8"))
            except (OSError, ValueError) as e:
                print(f"bad baseline JSON: {e}", file=sys.stderr)
                return 2
        else:
            old = extract([base])
            if old is None:
                return 2
        findings = diff(old, cur)
        report = dict(old_symbols=len(old), new_symbols=len(cur), findings=findings)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print(f"old={len(old)} new={len(cur)} findings={len(findings)}")
            for x in findings:
                print(f"  [{x['severity']}] {x['code']} {x['message']}")
        return 1 if any(x["severity"] in ("HIGH", "MEDIUM") for x in findings) else 0
    if args.json:
        print(json.dumps(dict(symbols=len(cur), api=cur), indent=2))
    else:
        print(f"symbols={len(cur)}")
        for name, info in sorted(cur.items()):
            if info["kind"] == "class":
                print(f"  class {name}: {', '.join(sorted(info['methods']))}")
            elif info["kind"] == "constant":
                print(f"  const {name} = {info['value']}")
            else:
                req = [p for p, d in info["params"].items() if d is None and not p.startswith("*")]
                print(f"  {info['kind']} {name}({', '.join(req)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
