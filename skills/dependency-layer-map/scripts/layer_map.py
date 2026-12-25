#!/usr/bin/env python3
"""Generate an architecture layer and dependency map for a Python package (offline)."""
import argparse
import ast
import json
import sys
from collections import defaultdict
from pathlib import Path

SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv", "build", "dist"}


def import_edges(path, root):
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, SyntaxError):
        return []
    edges = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                edges.append(a.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            if node.level == 0:
                edges.append(node.module)
            else:
                base = path.parent
                for _ in range(node.level - 1):
                    base = base.parent
                edges.append(".".join(base.relative_to(root).parts + (node.module.split(".")[0],)))
    return edges


def layer_of(mod, top_pkgs):
    parts = mod.split(".")
    if parts[0] in ("scripts", "bin", "cli", "cmd") or mod in ("main", "app", "server", "__main__"):
        return "entry"
    if parts[0] in ("tests", "test"):
        return "test"
    if len(parts) >= 3 and parts[0] in top_pkgs:
        return "subpackage"
    if parts[0] in ("core", "domain", "model", "models", "engine"):
        return "core"
    if parts[0] in ("util", "utils", "helpers", "common", "shared", "lib"):
        return "shared"
    return "application"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".", help="Python source root")
    ap.add_argument("--mermaid", action="store_true", help="Also print a Mermaid flowchart")
    ap.add_argument("--json", action="store_true", help="Emit structured JSON report")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    pyfiles = [p for p in root.rglob("*.py")
               if not any(part in SKIP for part in p.relative_to(root).parts)]
    if not pyfiles:
        print("error: no Python files found", file=sys.stderr)
        return 2
    mods = {}
    for p in sorted(pyfiles):
        if p.name == "__init__.py":
            continue
        rel = p.relative_to(root).with_suffix("")
        parts = [x for x in rel.parts if x != "__init__"]
        mod = ".".join(parts)
        if mod:
            mods[mod] = p
    top_pkgs = {m.split(".")[0] for m in mods}
    layers = {m: layer_of(m, top_pkgs) for m in mods}
    rank = {"entry": 0, "application": 1, "subpackage": 2, "core": 3, "shared": 4, "test": 5}
    graph = defaultdict(set)
    indeg = defaultdict(int)
    violations = []
    for mod, p in sorted(mods.items()):
        for imp in import_edges(p, root):
            target = None
            if imp in mods:
                target = imp
            else:
                cands = [m for m in mods if m == imp or m.startswith(imp + ".")]
                if len(cands) == 1:
                    target = cands[0]
            if not target or target == mod:
                continue
            graph[mod].add(target)
            indeg[target] += 1
            if rank[layers[target]] < rank[layers[mod]]:
                violations.append(dict(code="A001", severity="MEDIUM", source=mod, target=target,
                                       message=f"Lower layer '{layers[mod]}' imports higher layer '{layers[target]}'"))
    entries = sorted(m for m in mods if indeg[m] == 0)
    hubs = sorted(((m, indeg[m]) for m in mods if indeg[m] >= 3), key=lambda x: -x[1])
    leaves = sorted(m for m in mods if not graph[m])
    layer_counts = defaultdict(int)
    for l in layers.values():
        layer_counts[l] += 1
    report = dict(root=str(root), module_count=len(mods), layers=dict(layer_counts),
                  modules=[dict(module=m, layer=layers[m], path=str(mods[m].relative_to(root)),
                                outgoing=sorted(graph[m]), incoming=indeg[m]) for m in sorted(mods)],
                  entrypoints=entries, hubs=[dict(module=m, incoming=n) for m, n in hubs],
                  leaves=leaves, findings=violations)
    if args.mermaid:
        lines = ["flowchart TD"]
        for m in sorted(mods):
            lines.append(f'  {m.replace(".", "_")}["{m} ({layers[m]})"]')
        for src in sorted(graph):
            for dst in sorted(graph[src]):
                lines.append(f'  {src.replace(".", "_")} --> {dst.replace(".", "_")}')
        report["mermaid"] = "\n".join(lines)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Architecture map: {len(mods)} modules across {len(layer_counts)} layers, "
              f"{len(entries)} entrypoints, {len(violations)} layer violations")
        for l, n in sorted(layer_counts.items(), key=lambda x: rank.get(x[0], 9)):
            print(f"  {l:12s} {n}")
        print("Entrypoints:", ", ".join(entries[:10]) or "(none)")
        for v in violations[:10]:
            print(f"  [{v['severity']}] {v['code']} {v['source']} -> {v['target']}")
        if args.mermaid:
            print(report["mermaid"])
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
