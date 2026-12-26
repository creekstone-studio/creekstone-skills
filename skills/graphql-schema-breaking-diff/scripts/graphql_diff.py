#!/usr/bin/env python3
"""Detect breaking changes between two GraphQL SDL schema files.

Parses type/interface/input fields, field arguments, enums, unions and
scalars with lightweight line parsing, then compares old vs new and
classifies removals, type changes, required arguments and enum removals
as breaking. Additions are reported separately. Offline, stdlib only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

BLOCK_RE = re.compile(r"^(type|interface|input|enum)\s+(\w+)[^{]*\{(.*)$")
UNION_RE = re.compile(r"^union\s+(\w+)\s*=\s*(.+)$")
SCALAR_RE = re.compile(r"^scalar\s+(\w+)")
FIELD_RE = re.compile(r"^(\w+)\s*(?:\(([^)]*)\))?\s*:\s*(.+)$")


def split_args(argstr):
    out, depth, cur = [], 0, ""
    for ch in argstr or "":
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur)
    return [x.strip() for x in out if x.strip()]


def parse_args(argstr):
    args = {}
    for a in split_args(argstr):
        a = a.split("@", 1)[0].strip()
        if not a or ":" not in a:
            continue
        name, rest = a.split(":", 1)
        default = None
        if "=" in rest:
            rest, default = rest.split("=", 1)
            default = default.strip()
        typ = rest.strip()
        args[name.strip()] = {"type": typ, "default": default}
    return args


def parse_sdl(text):
    types = {}
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.split("#", 1)[0].strip()
        i += 1
        if not line or line.startswith('"""') or line.startswith('"'):
            continue
        line = re.sub(r"^extend\s+", "", line)
        m = BLOCK_RE.match(line)
        if m:
            kind, name = m.group(1), m.group(2)
            body = []
            rest = line.split("{", 1)[1]
            body.append(rest.split("}", 1)[0])
            if "}" not in rest:
                while i < len(lines):
                    l2 = lines[i].split("#", 1)[0].strip()
                    i += 1
                    if "}" in l2:
                        body.append(l2.split("}", 1)[0])
                        break
                    body.append(l2)
            if kind == "enum":
                vals = [x for x in re.split(r"[\s,]+", " ".join(body).strip())
                        if x and re.fullmatch(r"[A-Za-z_]\w*", x)]
                types[name] = {"kind": "enum", "values": vals}
            else:
                fields = {}
                blob = " ".join(b for b in body if b)
                # fields can span lines when arguments wrap; join and split on token boundaries
                for chunk in re.finditer(r"(\w+)\s*(?:\(([^)]*)\))?\s*:\s*([\[\]\w!]+)", blob):
                    fname, argstr, ftype = chunk.group(1), chunk.group(2), chunk.group(3)
                    if fname in ("type", "interface", "input", "enum"):
                        continue
                    fields[fname] = {"type": ftype, "args": parse_args(argstr or "")}
                types[name] = {"kind": kind, "fields": fields}
            continue
        m = UNION_RE.match(line)
        if m:
            types[m.group(1)] = {"kind": "union", "members": [x.strip() for x in m.group(2).split("|") if x.strip()]}
            continue
        m = SCALAR_RE.match(line)
        if m:
            types[m.group(1)] = {"kind": "scalar"}
    return types


def is_required(t):
    return t.strip().endswith("!")


def diff(old, new):
    breaking, additions = [], []

    def brk(rule, sev, target, message):
        breaking.append({"rule": rule, "severity": sev, "target": target, "message": message})

    def add(kind, target, message):
        additions.append({"kind": kind, "target": target, "message": message})

    for name in sorted(set(old) | set(new)):
        o, n = old.get(name), new.get(name)
        if o and not n:
            brk("G001", "HIGH", name, f"{o['kind']} {name} was removed")
            continue
        if n and not o:
            add("type_added", name, f"{n['kind']} {name} added")
            continue
        if o["kind"] != n["kind"]:
            brk("G002", "HIGH", name, f"{name}: kind changed from {o['kind']} to {n['kind']}")
            continue
        kind = o["kind"]
        if kind == "enum":
            for v in o["values"]:
                if v not in n["values"]:
                    brk("G008", "HIGH", f"{name}.{v}", f"enum value {v} removed")
            for v in n["values"]:
                if v not in o["values"]:
                    add("enum_value_added", f"{name}.{v}", f"enum value {v} added")
        elif kind in ("type", "interface", "input"):
            of, nf = o["fields"], n["fields"]
            for f in sorted(of):
                if f not in nf:
                    brk("G003", "HIGH", f"{name}.{f}", f"field {f} removed")
            for f in sorted(nf):
                if f not in of:
                    add("field_added", f"{name}.{f}", f"field {f}: {nf[f]['type']} added")
                    continue
                ot, nt = of[f]["type"], nf[f]["type"]
                if ot != nt:
                    brk("G004", "HIGH", f"{name}.{f}", f"field type changed from {ot} to {nt}")
                oa, na = of[f]["args"], nf[f]["args"]
                for an in sorted(na):
                    if an not in oa:
                        if is_required(na[an]["type"]) and na[an]["default"] is None:
                            brk("G005", "HIGH", f"{name}.{f}({an})", f"required argument {an}: {na[an]['type']} added")
                        else:
                            add("optional_arg_added", f"{name}.{f}({an})", f"optional argument {an}: {na[an]['type']} added")
                    elif oa[an]["type"] != na[an]["type"]:
                        brk("G007", "MEDIUM", f"{name}.{f}({an})", f"argument type changed from {oa[an]['type']} to {na[an]['type']}")
                for an in sorted(oa):
                    if an not in na:
                        brk("G006", "MEDIUM", f"{name}.{f}({an})", f"argument {an} removed")
        elif kind == "union":
            om, nm = set(o["members"]), set(n["members"])
            for m in sorted(om - nm):
                brk("G009", "MEDIUM", f"{name}|{m}", f"union member {m} removed")
            for m in sorted(nm - om):
                add("union_member_added", f"{name}|{m}", f"union member {m} added")
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    breaking.sort(key=lambda x: (order[x["severity"]], x["rule"], x["target"]))
    return breaking, additions


def main():
    ap = argparse.ArgumentParser(description="Diff two GraphQL schemas for breaking changes.")
    ap.add_argument("old", help="old schema .graphql file")
    ap.add_argument("new", help="new schema .graphql file")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        ot = Path(a.old).read_text(encoding="utf-8", errors="replace")
        nt = Path(a.new).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        print(f"error: cannot read schema: {e}", file=sys.stderr)
        sys.exit(2)
    old, new = parse_sdl(ot), parse_sdl(nt)
    if not old or not new:
        print("error: no type definitions parsed from one of the schemas", file=sys.stderr)
        sys.exit(2)
    breaking, additions = diff(old, new)
    if a.json:
        print(json.dumps({"old_types": len(old), "new_types": len(new),
                          "breaking": breaking, "additions": additions}, indent=2))
    else:
        print(f"types: {len(old)} -> {len(new)}  breaking: {len(breaking)}  additions: {len(additions)}")
        for b in breaking:
            print(f"[{b['rule']}] {b['severity']:<6} {b['target']}: {b['message']}")
        for x in additions:
            print(f"[ADD] {x['target']}: {x['message']}")
    sys.exit(1 if breaking else 0)


if __name__ == "__main__":
    main()
