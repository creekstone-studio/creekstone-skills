#!/usr/bin/env python3
"""Check module imports against declared architecture layers.

Input is a CSV of edges (from,to) between modules. Layers are declared
top to bottom, e.g. --layers "api>service>repo>util": a module may only
import from the same layer or a lower one. Reports upward imports,
layer skips, cycles, self imports and excessive fan-out. Offline only.
"""
import argparse
import csv
import json
import sys
from pathlib import Path


def read_edges(path):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
    except OSError as e:
        print(f"error: cannot read {path}: {e}", file=sys.stderr)
        sys.exit(2)
    if not rows or not {"from", "to"} <= set(rows[0].keys()):
        print("error: CSV needs header columns: from,to", file=sys.stderr)
        sys.exit(2)
    edges = []
    for i, r in enumerate(rows, 2):
        a, b = (r.get("from") or "").strip(), (r.get("to") or "").strip()
        if not a or not b:
            print(f"error: blank module on CSV line {i}", file=sys.stderr)
            sys.exit(2)
        edges.append((a, b))
    return edges


def layer_of(mod, layers):
    root = mod.split(".")[0]
    return root if root in layers else None


def find_cycles(edges):
    adj = {}
    for a, b in edges:
        adj.setdefault(a, set()).add(b)
    cycles, state, stack = set(), {}, []

    def dfs(u):
        state[u] = 1
        stack.append(u)
        for v in sorted(adj.get(u, ())):
            if state.get(v, 0) == 0:
                dfs(v)
            elif state.get(v) == 1:
                cyc = stack[stack.index(v):] + [v]
                cycles.add(tuple(cyc))
        stack.pop()
        state[u] = 2

    for n in sorted(adj):
        if state.get(n, 0) == 0:
            dfs(n)
    return sorted(cycles)


def audit(edges, layers, allow_skip, max_fanout):
    findings, unknown, skips = [], set(), 0
    fanout = {}
    for a, b in edges:
        fanout[a] = fanout.get(a, 0) + 1
        la, lb = layer_of(a, layers), layer_of(b, layers)
        if la is None or lb is None:
            unknown.update(x for x in (a, b) if layer_of(x, layers) is None)
            continue
        if a == b:
            findings.append({"rule": "L005", "severity": "LOW", "target": a,
                             "message": "module imports itself"})
            continue
        ia, ib = layers.index(la), layers.index(lb)
        if ib < ia:
            findings.append({"rule": "L001", "severity": "HIGH", "target": f"{a} -> {b}",
                             "message": f"upward dependency: {la} imports {lb}"})
        elif ib - ia > 1:
            skips += 1
            if not allow_skip:
                findings.append({"rule": "L003", "severity": "LOW", "target": f"{a} -> {b}",
                                 "message": f"layer skip: {la} imports {lb} directly"})
    for cyc in find_cycles(edges):
        findings.append({"rule": "L004", "severity": "HIGH", "target": " -> ".join(cyc),
                         "message": f"dependency cycle of {len(cyc) - 1} module(s)"})
    for mod, n in sorted(fanout.items()):
        if n > max_fanout:
            findings.append({"rule": "L006", "severity": "LOW", "target": mod,
                             "message": f"high fan-out: {n} outgoing imports (>{max_fanout})"})
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["rule"], f["target"]))
    meta = {"edges": len(edges), "layers": layers, "unknown_modules": sorted(unknown),
            "layer_skips": skips}
    return findings, meta


def main():
    ap = argparse.ArgumentParser(description="Check import edges against architecture layers.")
    ap.add_argument("edges", help="CSV file with columns from,to")
    ap.add_argument("--layers", default="api>service>repo>util",
                    help="layers from top to bottom separated by '>' (default api>service>repo>util)")
    ap.add_argument("--allow-skip", action="store_true", help="do not flag imported layers that skip one level")
    ap.add_argument("--max-fanout", type=int, default=10, help="outgoing import threshold per module (default 10)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    layers = [x.strip() for x in a.layers.split(">") if x.strip()]
    if len(layers) < 2:
        print("error: --layers needs at least two layers separated by '>'", file=sys.stderr)
        sys.exit(2)
    edges = read_edges(a.edges)
    if not edges:
        print("error: no edges in input", file=sys.stderr)
        sys.exit(2)
    findings, meta = audit(edges, layers, a.allow_skip, a.max_fanout)
    if a.json:
        print(json.dumps({"summary": meta, "findings": findings}, indent=2))
    else:
        print(f"edges: {meta['edges']}  layers: {' > '.join(layers)}  unknown modules: {len(meta['unknown_modules'])}  findings: {len(findings)}")
        for f in findings:
            print(f"[{f['rule']}] {f['severity']:<6} {f['target']}: {f['message']}")
        if meta["unknown_modules"]:
            print("unmapped: " + ", ".join(meta["unknown_modules"]))
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
