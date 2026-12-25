#!/usr/bin/env python3
"""Find port declarations and host-port collisions across project config files.

Read-only, offline, Python standard library only.
Exit codes: 0 no conflicts, 1 conflict found, 2 usage/input error.
"""
import argparse
import json
import re
import sys
from pathlib import Path

TEXT_EXT = {".yml", ".yaml", ".json", ".env", ".toml", ".ini", ".cfg", ".conf", ".sh", ".py", ".js", ".ts", ".Dockerfile"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
PATTERNS = [
    ("compose-port", re.compile(r"""(?m)^\s*-\s*["']?(\d{2,5}):(\d{2,5})["']?""")),
    ("expose", re.compile(r"(?m)^\s*EXPOSE\s+(\d{2,5})\b", re.I)),
    ("url-host", re.compile(r"(?:https?://|0\.0\.0\.0:|127\.0\.0\.1:|localhost:)(\d{2,5})\b", re.I)),
    ("env-assign", re.compile(r"(?m)^\s*[A-Z_]*(?:PORT|HTTP_PORT|LISTEN_PORT)[A-Z_]*\s*[:=]\s*['\"]?(\d{2,5})\b", re.I)),
    ("yaml-port", re.compile(r"(?m)^\s*port\s*:\s*['\"]?(\d{2,5})\b", re.I)),
    ("listen", re.compile(r"(?m)^\s*listen\s+(\d{2,5})\b", re.I)),
]


def is_config(p):
    return p.suffix.lower() in TEXT_EXT or p.name.startswith(".env") or p.name == "Dockerfile"


def scan(root):
    root = Path(root)
    if not root.is_dir():
        return None
    hits = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or not is_config(p):
            continue
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        rel = str(p.relative_to(root))
        for lineno, line in enumerate(text.splitlines(), 1):
            for kind, rx in PATTERNS:
                for m in rx.finditer(line):
                    port = int(m.group(1))
                    if 1 <= port <= 65535:
                        hits.append({"port": port, "source": rel, "line": lineno,
                                     "kind": kind, "snippet": " ".join(line.split())[:110]})
    by_port = {}
    for h in hits:
        by_port.setdefault(h["port"], []).append(h)
    conflicts = [{"port": port, "occurrences": len(items), "locations":
                  [{"source": x["source"], "line": x["line"], "kind": x["kind"]} for x in items]}
                 for port, items in sorted(by_port.items()) if len({(x["source"], x["line"]) for x in items}) > 1]
    return {"root": str(root), "declarations": len(hits), "distinct_ports": len(by_port),
            "conflicts": conflicts, "ports": [{"port": p, "occurrences": len(v)} for p, v in sorted(by_port.items())]}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".", help="project root")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    rep = scan(args.root)
    if rep is None:
        print(f"not a directory: {args.root}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        print(f"declarations={rep['declarations']} distinct_ports={rep['distinct_ports']} conflicts={len(rep['conflicts'])}")
        for c in rep["conflicts"]:
            locs = ", ".join(f"{x['source']}:{x['line']}" for x in c["locations"][:6])
            print(f"  CONFLICT port {c['port']} ({c['occurrences']}x): {locs}")
        if not rep["conflicts"]:
            print("  ports: " + ", ".join(str(x["port"]) for x in rep["ports"][:30]))
    return 1 if rep["conflicts"] else 0


if __name__ == "__main__":
    sys.exit(main())
