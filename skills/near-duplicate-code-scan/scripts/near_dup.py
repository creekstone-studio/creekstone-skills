#!/usr/bin/env python3
"""Detect near-duplicate Python functions via normalized AST token fingerprints."""
import argparse
import ast
import difflib
import json
import sys
from pathlib import Path

SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv", "build", "dist"}


def tokens(node, literal=False):
    out = []
    for n in ast.walk(node):
        if isinstance(n, ast.Name):
            out.append("ID:" + n.id if literal else "ID")
        elif isinstance(n, ast.Constant):
            out.append("CONST:" + repr(n.value)[:16] if literal else "CONST:" + type(n.value).__name__)
        elif isinstance(n, ast.Attribute):
            out.append("ATTR:" + n.attr if literal else "ATTR")
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out.append("DEF")
        elif isinstance(n, ast.arg):
            out.append("ARG:" + n.arg if literal else "ARG")
        else:
            out.append(type(n).__name__)
    return out


def collect(root):
    funcs = []
    for p in sorted(root.rglob("*.py")):
        if any(part in SKIP for part in p.relative_to(root).parts):
            continue
        try:
            tree = ast.parse(p.read_text(encoding="utf-8"), filename=str(p))
        except (OSError, SyntaxError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                toks = tokens(node)
                if len(toks) < 8:
                    continue
                funcs.append(dict(file=str(p.relative_to(root)), line=node.lineno,
                                  name=node.name, length=len(toks), tokens=toks,
                                  literal_tokens=tokens(node, literal=True)))
    return funcs


def similarity(a, b):
    tri = lambda xs: {tuple(xs[i:i + 3]) for i in range(max(0, len(xs) - 2))}

    def pair(xs, ys):
        ta, tb = tri(xs), tri(ys)
        jac = len(ta & tb) / len(ta | tb) if (ta | tb) else 0.0
        seq = difflib.SequenceMatcher(None, xs, ys).ratio()
        return max(jac, seq * 0.85)

    struct = pair(a["tokens"], b["tokens"])
    literal = pair(a["literal_tokens"], b["literal_tokens"])
    return round(0.75 * struct + 0.25 * literal, 3)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".", help="Python source directory")
    ap.add_argument("--threshold", type=float, default=0.82, help="Similarity threshold 0..1 (default 0.82)")
    ap.add_argument("--json", action="store_true", help="Emit structured JSON report")
    args = ap.parse_args()
    if not 0.5 <= args.threshold <= 1.0:
        print("error: --threshold must be between 0.5 and 1.0", file=sys.stderr)
        return 2
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    funcs = collect(root)
    pairs = []
    for i in range(len(funcs)):
        for j in range(i + 1, len(funcs)):
            a, b = funcs[i], funcs[j]
            if abs(a["length"] - b["length"]) > max(a["length"], b["length"]) * 0.5:
                continue
            sim = similarity(a, b)
            if sim >= args.threshold:
                kind = "identical_structure" if sim >= 0.98 else "near_duplicate"
                pairs.append(dict(similarity=sim, kind=kind,
                                  a=f"{a['file']}:{a['line']} {a['name']}",
                                  b=f"{b['file']}:{b['line']} {b['name']}"))
    pairs.sort(key=lambda x: -x["similarity"])
    report = dict(functions_scanned=len(funcs), threshold=args.threshold,
                  duplicate_pairs=pairs,
                  recommendation="Extract shared logic into one helper and keep thin wrappers if both APIs are needed.")
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Near-duplicate scan: {len(funcs)} functions, {len(pairs)} pair(s) >= {args.threshold}")
        for p in pairs[:20]:
            print(f"  [{p['similarity']:.3f}] {p['kind']}: {p['a']}  <->  {p['b']}")
    return 1 if pairs else 0


if __name__ == "__main__":
    sys.exit(main())
