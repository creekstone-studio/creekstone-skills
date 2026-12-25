#!/usr/bin/env python3
"""Find circular imports in a Python package using AST and Tarjan SCC.

Read-only, offline, Python standard library only.
Exit codes: 0 no cycles, 1 cycles found, 2 usage/input error.
"""
import argparse
import ast
import json
import sys
from pathlib import Path


def module_tree(root):
    """Map dotted module names to file paths for a package directory."""
    root = Path(root).resolve()
    base_name = root.name
    modules = {}
    for f in sorted(root.rglob("*.py")):
        rel = f.relative_to(root)
        parts = list(rel.with_suffix("").parts)
        if parts[-1] == "__init__":
            parts = parts[:-1]
        name = ".".join([base_name] + parts) if parts else base_name
        modules[name] = f
    return root, base_name, modules


def resolve_imports(root, base_name, modules):
    """Build graph of intra-package module edges."""
    graph = {m: set() for m in modules}
    root_parent = root.parent
    for name, path in modules.items():
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, SyntaxError):
            continue
        pkg_parts = name.split(".")
        for node in ast.walk(tree):
            targets = []
            if isinstance(node, ast.Import):
                targets = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                aliases = [alias.name for alias in node.names]
                if node.level:
                    cur = pkg_parts[:-1] if path.name != "__init__.py" else pkg_parts
                    up = node.level - 1
                    base = cur[:len(cur) - up] if up else cur
                    stem = ".".join(base + ([node.module] if node.module else []))
                else:
                    stem = node.module or ""
                targets = [".".join(x for x in (stem, a) if x) for a in aliases] or ([stem] if stem else [])
            for t in targets:
                t = t.strip(".")
                for cand in (t, t + "." + (path.stem if path.stem != "__init__" else "")):
                    if cand in modules and cand != name:
                        graph[name].add(cand)
                # also connect to nearest parent package module
                parts = t.split(".")
                while parts:
                    cand = ".".join(parts)
                    if cand in modules and cand != name:
                        graph[name].add(cand)
                        break
                    parts.pop()
    return graph


def tarjan(graph):
    index = {}
    low = {}
    stack = []
    on_stack = set()
    sccs = []
    counter = [0]

    def strong(v):
        index[v] = low[v] = counter[0]
        counter[0] += 1
        stack.append(v)
        on_stack.add(v)
        for w in sorted(graph.get(v, ())):
            if w not in index:
                strong(w)
                low[v] = min(low[v], low[w])
            elif w in on_stack:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                on_stack.remove(w)
                comp.append(w)
                if w == v:
                    break
            sccs.append(sorted(comp))

    for v in sorted(graph):
        if v not in index:
            strong(v)
    return sccs


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", nargs="?", default=".", help="Python package directory (or a .py file)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    p = Path(args.root)
    if p.is_file() and p.suffix == ".py":
        p = p.parent
    if not p.is_dir():
        print(f"not a directory: {p}", file=sys.stderr)
        return 2
    root, base_name, modules = module_tree(p)
    if not modules:
        print(f"no .py files under {p}", file=sys.stderr)
        return 2
    graph = resolve_imports(root, base_name, modules)
    sccs = tarjan(graph)
    cycles = [c for c in sccs if len(c) > 1] + [
        [m] for m, deps in graph.items() if m in deps
    ]
    edges = sum(len(v) for v in graph.values())
    out = {"root": str(root), "modules": len(modules), "edges": edges,
           "cycles": cycles, "cycle_count": len(cycles)}
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"modules={len(modules)} edges={edges} cycles={len(cycles)}")
        for c in cycles:
            print("  CYCLE: " + " -> ".join(c + [c[0]]))
    return 1 if cycles else 0


if __name__ == "__main__":
    sys.exit(main())
