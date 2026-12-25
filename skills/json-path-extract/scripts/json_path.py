#!/usr/bin/env python3
"""json-path-extract: evaluate a practical JSONPath subset offline."""
import argparse
import json
import re
import sys
from pathlib import Path

TOKEN_RE = re.compile(
    r'\$\.?|'
    r'\.\.([A-Za-z_][\w-]*|\*)|'
    r'\.([A-Za-z_][\w-]*|\*)|'
    r'\[\s*(\?[^\]]+|\d+|\*|"[^"]*"|\'[^\']*\')\s*\]'
)


def parse_path(expr):
    """Return a list of steps: ('key', name), ('wild',), ('index', i),
    ('recurse', name), ('filter', key, value, op)."""
    s = expr.strip()
    if not s:
        raise ValueError("empty path")
    pos = 0
    if s.startswith("$"):
        pos = 1
    steps = []
    while pos < len(s):
        m = TOKEN_RE.match(s, pos)
        if not m:
            raise ValueError(f"unexpected path syntax near {s[pos:]!r}")
        pos = m.end()
        if m.group(1):
            steps.append(("recurse", m.group(1)))
        elif m.group(2):
            steps.append(("key", m.group(2)) if m.group(2) != "*" else ("wild",))
        elif m.group(3):
            tok = m.group(3)
            if tok.startswith("?"):
                fm = re.match(r"^\?\s*([A-Za-z_][\w-]*)\s*(==|!=|=)\s*(.+)$", tok)
                if not fm:
                    raise ValueError(f"unsupported filter {tok!r}")
                val = fm.group(3).strip()
                if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
                    val = val[1:-1]
                elif val in ("true", "false", "null"):
                    val = json.loads(val)
                else:
                    try:
                        val = int(val)
                    except ValueError:
                        try:
                            val = float(val)
                        except ValueError:
                            pass
                steps.append(("filter", fm.group(1), fm.group(2), val))
            elif tok == "*":
                steps.append(("wild",))
            elif tok.isdigit():
                steps.append(("index", int(tok)))
            else:
                steps.append(("key", tok[1:-1]))
        elif m.group(0) == "$." and pos == len(s):
            continue
        else:
            continue
    if not steps:
        raise ValueError("path has no selectors")
    return steps


def collect(node, step, origin=()):
    kind = step[0]
    out = []
    if kind == "key":
        if isinstance(node, dict) and step[1] in node:
            out.append((node[step[1]], origin + (step[1],)))
    elif kind == "index":
        if isinstance(node, list) and -len(node) <= step[1] < len(node):
            out.append((node[step[1]], origin + (str(step[1]),)))
    elif kind == "wild":
        if isinstance(node, dict):
            for k, v in node.items():
                out.append((v, origin + (k,)))
        elif isinstance(node, list):
            for i, v in enumerate(node):
                out.append((v, origin + (str(i),)))
    elif kind == "filter":
        key, op, val = step[1], step[2], step[3]
        if isinstance(node, list):
            for i, item in enumerate(node):
                if isinstance(item, dict) and key in item:
                    cur = item[key]
                    hit = (cur == val) if op in ("=", "==") else (cur != val)
                    if hit:
                        out.append((item, origin + (str(i),)))
        elif isinstance(node, dict) and isinstance(node.get(key), (list, dict)):
            for v in node[key] if isinstance(node[key], list) else [node[key]]:
                if isinstance(v, dict) and key in v:
                    cur = v[key]
                    hit = (cur == val) if op in ("=", "==") else (cur != val)
                    if hit:
                        out.append((v, origin + (key,)))
    elif kind == "recurse":
        target = step[1]
        def walk(cur, trail):
            if isinstance(cur, dict):
                for k, v in cur.items():
                    nt = trail + (k,)
                    if target == "*" or k == target:
                        out.append((v, nt))
                    walk(v, nt)
            elif isinstance(cur, list):
                for i, v in enumerate(cur):
                    walk(v, trail + (str(i),))
        walk(node, origin)
    return out


def evaluate(data, steps):
    cur = [(data, ())]
    for step in steps:
        nxt = []
        for val, trail in cur:
            nxt.extend(collect(val, step, trail))
        cur = nxt
        if not cur:
            break
    return cur


def main():
    ap = argparse.ArgumentParser(description="Evaluate a JSONPath subset against JSON data.")
    ap.add_argument("source", help="JSON file path, or '-' for stdin")
    ap.add_argument("path", help="JSONPath expression, e.g. $.users[*].name")
    ap.add_argument("--json", action="store_true", help="emit structured JSON result")
    args = ap.parse_args()

    try:
        steps = parse_path(args.path)
        if args.source == "-":
            text = sys.stdin.read()
            label = "<stdin>"
        else:
            p = Path(args.source)
            text = p.read_text(encoding="utf-8-sig")
            label = p.name
        data = json.loads(text)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    matches = evaluate(data, steps)
    findings = [] if matches else [
        dict(code="J001", severity="INFO", message=f"path {args.path!r} matched no values")
    ]
    if args.json:
        print(json.dumps({
            "source": label,
            "path": args.path,
            "count": len(matches),
            "matches": [{"location": ".".join(t) or "$", "value": v} for v, t in matches],
            "findings": findings,
        }, ensure_ascii=False, indent=2))
    else:
        for v, _ in matches:
            print(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
    return 0 if matches else 1


if __name__ == "__main__":
    sys.exit(main())
