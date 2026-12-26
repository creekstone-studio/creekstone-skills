#!/usr/bin/env python3
"""Detect drift between a design-token JSON source and CSS custom properties.

Usage:
  python3 token_drift.py tokens.json styles.css [--json]
Exit codes: 0 = tokens and CSS agree, 1 = drift found, 2 = input error.
tokens.json: nested objects, e.g. {"color": {"primary": "#2563eb"}}; dotted path is the token name,
  with dots replaced by hyphens for the CSS variable name (color.primary -> --color-primary).
styles.css: declarations such as --color-primary: #2563eb; and references var(--color-muted).
"""
import argparse
import json
import re
import sys
from pathlib import Path

DECL_RE = re.compile(r"(--[A-Za-z0-9_-]+)\s*:\s*([^;{}]+)")
VAR_RE = re.compile(r"var\(\s*(--[A-Za-z0-9_-]+)\s*(?:,[^)]*)?\)")


def flatten(obj, prefix=""):
    out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.update(flatten(v, f"{prefix}.{k}" if prefix else str(k)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.update(flatten(v, f"{prefix}[{i}]"))
    else:
        out[prefix] = obj
    return out


def norm(v):
    s = str(v).strip().lower()
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s*([,])\s*", r"\1 ", s)
    if re.fullmatch(r"#[0-9a-f]{3}", s):
        s = "#" + "".join(c * 2 for c in s[1:])
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tokens_json")
    ap.add_argument("css_path")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        raw = json.loads(Path(a.tokens_json).read_text(encoding="utf-8"))
        css = Path(a.css_path).read_text(encoding="utf-8")
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if not isinstance(raw, dict):
        print("error: tokens.json must be an object", file=sys.stderr)
        return 2
    flat = flatten(raw)
    if not flat:
        print("error: tokens.json has no leaf values", file=sys.stderr)
        return 2

    tok = {"--" + k.replace(".", "-").replace("_", "-"): v for k, v in flat.items()}
    decls = {}
    for m in DECL_RE.finditer(css):
        name, val = m.group(1), m.group(2).strip()
        decls.setdefault(name, []).append(val)
    refs = set(VAR_RE.findall(css))

    drifts = []
    for name, val in sorted(tok.items()):
        if name not in decls:
            drifts.append({"code": "MISSING_IN_CSS", "token": name, "json_value": val,
                           "detail": "declared in tokens.json but not defined as a CSS custom property"})
        elif norm(val) not in [norm(x) for x in decls[name]]:
            drifts.append({"code": "VALUE_MISMATCH", "token": name, "json_value": val,
                           "css_value": decls[name][0], "detail": "CSS value differs from token source"})
        if name not in refs:
            drifts.append({"code": "UNUSED_TOKEN", "token": name,
                           "detail": "defined but never referenced via var() in this stylesheet"})
    for name in sorted(set(decls) - set(tok)):
        drifts.append({"code": "EXTRA_IN_CSS", "token": name, "css_value": decls[name][0],
                       "detail": "CSS custom property has no counterpart in tokens.json"})
    for name in sorted(refs - set(decls)):
        drifts.append({"code": "UNDEFINED_REFERENCE", "token": name,
                       "detail": "var() references a custom property that is never defined in this stylesheet"})

    by_code = {}
    for d in drifts:
        by_code[d["code"]] = by_code.get(d["code"], 0) + 1
    flagged = bool(drifts)
    result = {"tokens_in_json": len(tok), "css_declarations": len(decls), "css_var_references": len(refs),
              "drift_count": len(drifts), "by_code": by_code, "drifts": drifts, "flagged": flagged}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"{len(tok)} tokens, {len(decls)} CSS vars, {len(refs)} references, {len(drifts)} drifts")
        for d in drifts:
            extra = f" json={d.get('json_value')} css={d.get('css_value')}" if "json_value" in d else ""
            print(f"{d['code']} {d['token']}{extra}")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
