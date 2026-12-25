#!/usr/bin/env python3
"""Compare two OpenAPI (2.0 / 3.x) JSON specs and flag breaking changes.

Usage:
  python3 openapi_diff.py old.json new.json [--json] [--fail-on warning|breaking|never]
Exit codes: 0 = no blocking change, 1 = breaking changes found, 2 = usage/parse error.
"""
import argparse
import json
import sys
from pathlib import Path

METHODS = {"get", "put", "post", "delete", "options", "head", "patch", "trace"}


def deref(spec, node, depth=0):
    if depth > 8 or not isinstance(node, dict):
        return node
    if "$ref" in node and isinstance(node["$ref"], str) and node["$ref"].startswith("#/"):
        parts = node["$ref"][2:].split("/")
        cur = spec
        for p in parts:
            p = p.replace("~1", "/").replace("~0", "~")
            cur = cur.get(p) if isinstance(cur, dict) else None
            if cur is None:
                return node
        return deref(spec, cur, depth + 1)
    return node


def schema_type(spec, schema):
    schema = deref(spec, schema) or {}
    if not isinstance(schema, dict):
        return None
    if "type" in schema:
        return schema["type"]
    for k in ("allOf", "oneOf", "anyOf"):
        if k in schema and schema[k]:
            return schema_type(spec, deref(spec, schema[k][0]))
    if "properties" in schema:
        return "object"
    if "items" in schema:
        return "array"
    return None


def params_of(spec, op, path_item):
    raw = []
    for p in path_item.get("parameters", []) or []:
        raw.append(deref(spec, p))
    for p in op.get("parameters", []) or []:
        raw.append(deref(spec, p))
    out = {}
    for p in raw:
        if isinstance(p, dict) and p.get("name"):
            out[(p["name"], p.get("in", "query"))] = p
    return out


def required_body(spec, op):
    rb = deref(spec, op.get("requestBody"))
    if isinstance(rb, dict):
        return bool(rb.get("required")) or False
    return False


def schema_props(spec, schema):
    s = deref(spec, schema)
    if not isinstance(s, dict):
        return {}, set()
    props = s.get("properties") or {}
    req = set(s.get("required") or [])
    return props, req


def compare(old, new):
    changes = []

    def add(sev, kind, where, detail):
        changes.append({"severity": sev, "kind": kind, "where": where, "detail": detail})

    old_paths = old.get("paths") or {}
    new_paths = new.get("paths") or {}

    for path in sorted(set(old_paths) | set(new_paths)):
        po, pn = old_paths.get(path), new_paths.get(path)
        if po is not None and pn is None:
            add("breaking", "path_removed", path, "path removed")
            continue
        if po is None and pn is not None:
            for m in sorted(k for k in pn if k in METHODS):
                add("info", "endpoint_added", f"{m.upper()} {path}", "new endpoint")
            continue
        po, pn = deref(old, po), deref(new, pn)
        for m in sorted(set(k for k in po if k in METHODS) | set(k for k in pn if k in METHODS)):
            oo, on = po.get(m), pn.get(m)
            w = f"{m.upper()} {path}"
            if oo is not None and on is None:
                add("breaking", "operation_removed", w, "operation removed")
                continue
            if oo is None and on is not None:
                add("info", "operation_added", w, "operation added")
                continue
            oo, on = deref(old, oo), deref(new, on)
            op_o, op_n = params_of(old, oo, po), params_of(new, on, pn)
            for key in sorted(set(op_o) - set(op_n), key=str):
                add("breaking", "param_removed", w, f"parameter removed: {key[0]} ({key[1]})")
            for key in sorted(set(op_n) - set(op_o), key=str):
                if op_n[key].get("required") and key[1] in ("path", "query", "header", "cookie"):
                    add("breaking", "required_param_added", w, f"new required parameter: {key[0]} ({key[1]})")
                else:
                    add("info", "param_added", w, f"new optional parameter: {key[0]} ({key[1]})")
            for key in set(op_o) & set(op_n):
                p_o, p_n = op_o[key], op_n[key]
                if not p_o.get("required") and p_n.get("required") and key[1] != "path":
                    add("breaking", "param_became_required", w, f"{key[0]} ({key[1]}) became required")
                to, tn = schema_type(old, p_o.get("schema")), schema_type(new, p_n.get("schema"))
                if to and tn and to != tn:
                    add("breaking", "param_type_changed", w, f"{key[0]} ({key[1]}): {to} -> {tn}")

            # request body
            rb_o, rb_n = required_body(old, oo), required_body(new, on)
            if rb_n and not rb_o:
                add("breaking", "request_body_became_required", w, "requestBody became required")
            if rb_o and not rb_n:
                add("info", "request_body_optional", w, "requestBody no longer required")
            sch_o = deref(old, (deref(old, oo.get("requestBody")) or {}).get("content", {}).get("application/json", {}).get("schema"))
            sch_n = deref(new, (deref(new, on.get("requestBody")) or {}).get("content", {}).get("application/json", {}).get("schema"))
            if isinstance(sch_o, dict) and isinstance(sch_n, dict):
                props_o, req_o = schema_props(old, sch_o)
                props_n, req_n = schema_props(new, sch_n)
                for p in sorted(req_n - req_o):
                    add("breaking", "required_field_added", w, f"request field became required: {p}")
                for p in sorted(set(props_o) - set(props_n)):
                    add("breaking", "request_field_removed", w, f"request field removed: {p}")
                for p in sorted(set(props_o) & set(props_n)):
                    to = schema_type(old, props_o[p])
                    tn = schema_type(new, props_n[p])
                    if to and tn and to != tn:
                        add("breaking", "request_field_type_changed", w, f"{p}: {to} -> {tn}")

            # responses
            resp_o = oo.get("responses") or {}
            resp_n = on.get("responses") or {}
            for code in sorted(set(resp_o) - set(resp_n), key=str):
                add("breaking", "response_removed", w, f"response {code} removed")
            for code in sorted(set(resp_n) - set(resp_o), key=str):
                add("info", "response_added", w, f"response {code} added")
            for code in set(resp_o) & set(resp_n):
                so = deref(old, (deref(old, resp_o[code]) or {}).get("content", {}).get("application/json", {}).get("schema"))
                sn = deref(new, (deref(new, resp_n[code]) or {}).get("content", {}).get("application/json", {}).get("schema"))
                if isinstance(so, dict) and isinstance(sn, dict):
                    po_, _ = schema_props(old, so)
                    pn_, req_n = schema_props(new, sn)
                    for p in sorted(set(po_) - set(pn_)):
                        add("breaking", "response_field_removed", w, f"[{code}] response field removed: {p}")
                    for p in sorted(req_n):
                        add("breaking", "response_required_field_narrowed", w, f"[{code}] response field now required: {p}")
                    for p in sorted(set(po_) & set(pn_)):
                        to, tn = schema_type(old, po_[p]), schema_type(new, pn_[p])
                        if to and tn and to != tn:
                            add("breaking", "response_field_type_changed", w, f"[{code}] {p}: {to} -> {tn}")
    return changes


def main():
    ap = argparse.ArgumentParser(description="OpenAPI breaking change check (JSON specs).")
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on", choices=["breaking", "warning", "never"], default="breaking")
    args = ap.parse_args()

    try:
        old = json.loads(Path(args.old).read_text(encoding="utf-8"))
        new = json.loads(Path(args.new).read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"error: cannot read specs (JSON only): {exc}", file=sys.stderr)
        return 2
    if not isinstance(old, dict) or not isinstance(new, dict):
        print("error: specs must be JSON objects", file=sys.stderr)
        return 2

    changes = compare(old, new)
    breaking = [c for c in changes if c["severity"] == "breaking"]
    result = {"old": old.get("info", {}).get("version"), "new": new.get("info", {}).get("version"),
              "breaking": len(breaking), "total": len(changes), "changes": changes}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"breaking: {len(breaking)}  total changes: {len(changes)}")
        for c in changes:
            print(f"  [{c['severity'].upper()}] {c['kind']} {c['where']} - {c['detail']}")
        if not changes:
            print("no changes detected")
    if args.fail_on == "never":
        return 0
    return 1 if breaking else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
