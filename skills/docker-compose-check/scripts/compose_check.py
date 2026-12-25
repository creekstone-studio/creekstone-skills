#!/usr/bin/env python3
"""Static checks for Docker Compose YAML without third-party parsers.

Read-only, offline, Python standard library only.
Exit codes: 0 clean, 1 errors found, 2 usage/input error.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SECRET_ENV = re.compile(r"(?i)(password|passwd|secret|token|api_key|access_key)\s*[:=]")


def parse_simple_yaml(text):
    """Parse the indentation structure used by typical compose files."""
    root = {}
    stack = [(-1, root)]
    clean = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        clean.append((lineno, len(line) - len(line.lstrip(" ")), line.strip()))
    for idx, (lineno, indent, body) in enumerate(clean):
        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        if body.startswith("- "):
            if isinstance(parent, list):
                parent.append(_scalar(body[2:].strip()))
            continue
        m = re.match(r"^([A-Za-z0-9_.\-]+)\s*:\s*(.*)$", body)
        if not m:
            continue
        key, val = m.group(1), m.group(2).strip()
        if val == "":
            nxt = clean[idx + 1] if idx + 1 < len(clean) else None
            is_list = bool(nxt and nxt[1] > indent and nxt[2].startswith("- "))
            child = [] if is_list else {}
            parent[key] = child
            stack.append((indent, child))
        elif val.startswith("[") and val.endswith("]"):
            parent[key] = [_scalar(x) for x in val[1:-1].split(",") if x.strip()]
        else:
            parent[key] = _scalar(val)
    return root


def _scalar(s):
    s = s.strip().strip('"').strip("'")
    if s.lower() in ("true", "false"):
        return s.lower() == "true"
    return s


def as_list(v):
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


def port_host(spec):
    s = str(spec).strip().strip('"')
    if ":" in s:
        return s.split(":")[0]
    return s


def check(text, name="compose.yaml"):
    doc = parse_simple_yaml(text)
    services = doc.get("services") if isinstance(doc.get("services"), dict) else {}
    top_volumes = doc.get("volumes") if isinstance(doc.get("volumes"), dict) else {}
    top_networks = doc.get("networks") if isinstance(doc.get("networks"), dict) else {}
    findings = []

    def add(code, sev, msg):
        findings.append({"code": code, "severity": sev, "message": msg})

    if not services:
        add("C000", "error", "no services: block found")
        return {"file": name, "services": [], "findings": findings}
    if "version" in doc:
        add("C008", "info", "top-level version: is obsolete in Compose v2")
    for sname, svc in services.items():
        if not isinstance(svc, dict):
            continue
        if "image" not in svc and "build" not in svc:
            add("C001", "error", f"service {sname!r} has neither image nor build")
        if svc.get("privileged") is True:
            add("C006", "error", f"service {sname!r} runs privileged")
        if str(svc.get("network_mode", "")) == "host":
            add("C006", "warning", f"service {sname!r} uses network_mode: host")
        for item in as_list(svc.get("environment")):
            if isinstance(item, str) and SECRET_ENV.search(item) and "${" not in item:
                add("C007", "error", f"service {sname!r} hard-codes a secret-shaped environment value")
        for item in as_list(svc.get("volumes")):
            src = str(item).split(":")[0]
            if src and "/" not in src and not src.startswith(".") and src not in top_volumes and "${" not in src:
                add("C005", "warning", f"service {sname!r} references undeclared named volume {src!r}")
        for item in as_list(svc.get("networks")):
            n = str(item).split(":")[0]
            if n and n not in top_networks:
                add("C005", "warning", f"service {sname!r} references undeclared network {n!r}")

    # depends_on references and cycles
    graph = {s: [] for s in services}
    for sname, svc in services.items():
        if not isinstance(svc, dict):
            continue
        for dep in as_list(svc.get("depends_on")):
            d = str(dep).split(":")[0]
            if d not in services:
                add("C002", "error", f"service {sname!r} depends_on undefined service {d!r}")
            else:
                graph[sname].append(d)
    seen, stack, cycles = set(), [], []

    def dfs(v):
        seen.add(v); stack.append(v)
        for w in graph.get(v, []):
            if w in stack:
                cycles.append(" -> ".join(stack[stack.index(w):] + [w]))
            elif w not in seen:
                dfs(w)
        stack.pop()

    for s in graph:
        if s not in seen:
            dfs(s)
    for c in cycles:
        add("C003", "error", "depends_on cycle: " + c)

    # host port collisions
    port_owners = {}
    for sname, svc in services.items():
        if not isinstance(svc, dict):
            continue
        for item in as_list(svc.get("ports")):
            host = port_host(item)
            if host and "${" not in host:
                port_owners.setdefault(host, []).append(sname)
    for host, owners in port_owners.items():
        if len(set(owners)) > 1:
            add("C004", "error", f"host port {host} bound by multiple services: {', '.join(sorted(set(owners)))}")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"file": name, "services": sorted(services), "errors": errors,
            "warnings": warnings, "findings": findings}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path", nargs="?", default="docker-compose.yml")
    ap.add_argument("--strict", action="store_true", help="also fail on warnings")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    p = Path(args.path)
    if not p.is_file():
        print(f"not a file: {p}", file=sys.stderr)
        return 2
    rep = check(p.read_text(encoding="utf-8", errors="replace"), str(p))
    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        print(f"{p}: services={len(rep['services'])} errors={rep['errors']} warnings={rep['warnings']}")
        for f in rep["findings"]:
            print(f"  [{f['severity']:<7}] {f['code']} {f['message']}")
    return 1 if rep["errors"] or (args.strict and rep["warnings"]) else 0


if __name__ == "__main__":
    sys.exit(main())
