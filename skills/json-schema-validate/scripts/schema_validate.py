#!/usr/bin/env python3
"""Validate JSON documents against a JSON Schema (draft-07 subset).

Supported: type, required, properties, additionalProperties, enum, const, pattern,
minLength, maxLength, minimum, maximum, exclusiveMinimum, exclusiveMaximum,
minItems, maxItems, items, uniqueItems, minProperties, maxProperties,
allOf, anyOf, oneOf, not, local $ref (#/...).
Exit codes: 0 valid, 1 validation errors, 2 usage/input error.
"""
import argparse
import json
import re
import sys
from pathlib import Path

TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "boolean": lambda v: isinstance(v, bool),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "null": lambda v: v is None,
}


def resolve_ref(ref, root):
    if not ref.startswith("#/"):
        return None
    node = root
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if isinstance(node, dict) and part in node:
            node = node[part]
        else:
            return None
    return node


def validate(value, schema, root, path="$"):
    errs = []
    if schema is True:
        return errs
    if schema is False:
        return [f"{path}: false schema rejects every value"]
    if not isinstance(schema, dict):
        return [f"{path}: schema must be an object or boolean"]
    if "$ref" in schema:
        target = resolve_ref(schema["$ref"], root)
        if target is None:
            return [f"{path}: unresolvable $ref {schema['$ref']}"]
        return validate(value, target, root, path)
    t = schema.get("type")
    if t:
        allowed = t if isinstance(t, list) else [t]
        if not any(TYPES.get(x, lambda _: True)(value) for x in allowed):
            return [f"{path}: expected type {'|'.join(allowed)}, got {type(value).__name__}"]
    if "const" in schema and value != schema["const"]:
        errs.append(f"{path}: const mismatch (expected {schema['const']!r})")
    if "enum" in schema and value not in schema["enum"]:
        errs.append(f"{path}: value not in enum")
    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errs.append(f"{path}: shorter than minLength {schema['minLength']}")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            errs.append(f"{path}: longer than maxLength {schema['maxLength']}")
        if "pattern" in schema:
            try:
                if not re.search(schema["pattern"], value):
                    errs.append(f"{path}: does not match pattern {schema['pattern']!r}")
            except re.error as e:
                errs.append(f"{path}: invalid schema pattern: {e}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errs.append(f"{path}: below minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errs.append(f"{path}: above maximum {schema['maximum']}")
        if "exclusiveMinimum" in schema and value <= schema["exclusiveMinimum"]:
            errs.append(f"{path}: must be > {schema['exclusiveMinimum']}")
        if "exclusiveMaximum" in schema and value >= schema["exclusiveMaximum"]:
            errs.append(f"{path}: must be < {schema['exclusiveMaximum']}")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errs.append(f"{path}: fewer than minItems {schema['minItems']}")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errs.append(f"{path}: more than maxItems {schema['maxItems']}")
        if schema.get("uniqueItems"):
            seen = set()
            for x in value:
                k = json.dumps(x, sort_keys=True)
                if k in seen:
                    errs.append(f"{path}: duplicate items")
                    break
                seen.add(k)
        items = schema.get("items")
        if isinstance(items, dict) or isinstance(items, bool):
            for i, x in enumerate(value):
                errs.extend(validate(x, items, root, f"{path}[{i}]"))
        elif isinstance(items, list):
            for i, sub in enumerate(items):
                if i < len(value):
                    errs.extend(validate(value[i], sub, root, f"{path}[{i}]"))
            if schema.get("additionalItems") is False and len(value) > len(items):
                errs.append(f"{path}: extra items not allowed")
    if isinstance(value, dict):
        if "minProperties" in schema and len(value) < schema["minProperties"]:
            errs.append(f"{path}: fewer than minProperties {schema['minProperties']}")
        if "maxProperties" in schema and len(value) > schema["maxProperties"]:
            errs.append(f"{path}: more than maxProperties {schema['maxProperties']}")
        for req in schema.get("required", []):
            if req not in value:
                errs.append(f"{path}: missing required property {req!r}")
        props = schema.get("properties") or {}
        for k, v in value.items():
            if k in props:
                errs.extend(validate(v, props[k], root, f"{path}.{k}"))
            elif "additionalProperties" in schema:
                ap = schema["additionalProperties"]
                if ap is False:
                    errs.append(f"{path}.{k}: additional property not allowed")
                elif isinstance(ap, (dict, bool)):
                    errs.extend(validate(v, ap, root, f"{path}.{k}"))
    for key, expected in (("allOf", True), ("anyOf", False), ("oneOf", None)):
        subs = schema.get(key)
        if not isinstance(subs, list) or not subs:
            continue
        passed = sum(0 if validate(value, s, root, path) else 1 for s in subs)
        if key == "allOf" and passed != len(subs):
            errs.append(f"{path}: allOf failed ({passed}/{len(subs)} matched)")
        elif key == "anyOf" and passed < 1:
            errs.append(f"{path}: anyOf failed (0/{len(subs)} matched)")
        elif key == "oneOf" and passed != 1:
            errs.append(f"{path}: oneOf failed ({passed}/{len(subs)} matched)")
    if "not" in schema and not validate(value, schema["not"], root, path):
        errs.append(f"{path}: value matched forbidden 'not' schema")
    return errs


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("document", help="JSON document to validate")
    ap.add_argument("schema", help="JSON Schema file")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        doc = json.loads(Path(args.document).read_text(encoding="utf-8-sig"))
        schema = json.loads(Path(args.schema).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        print(f"cannot read JSON input: {e}", file=sys.stderr)
        return 2
    errs = validate(doc, schema, schema)
    out = {"document": args.document, "schema": args.schema, "valid": not errs,
           "error_count": len(errs), "errors": errs}
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(("VALID" if not errs else f"INVALID ({len(errs)} errors)") + f"  {args.document}")
        for e in errs:
            print("  - " + e)
    return 0 if not errs else 1


if __name__ == "__main__":
    sys.exit(main())
