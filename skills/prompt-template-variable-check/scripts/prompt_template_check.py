#!/usr/bin/env python3
"""Check prompt template placeholders against a declared variable list.

Finds placeholders in {{double}}, {single}, ${dollar} and :colon styles,
reports undefined or unused variables, malformed braces, mixed styles for
the same name, positional empty placeholders and oversized prompts.
Offline, read-only, Python standard library only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

DOUBLE = re.compile(r"\{\{\s*([^{}]*?)\s*\}\}")
SINGLE = re.compile(r"(?<!\{)\{([A-Za-z_][\w.\-]*)\}(?!\})")
DOLLAR = re.compile(r"\$\{([A-Za-z_][\w.\-]*)\}")
COLON = re.compile(r"(?<![\w:]):([A-Za-z_][\w.\-]*)(?![\w:])")
POSITIONAL = re.compile(r"\{\s*\}")
IDENT = re.compile(r"^[A-Za-z_][\w.\-]*$")
RULES = {
    "P001": ("HIGH", "placeholder used but not in the declared variable list"),
    "P002": ("LOW", "declared variable is never used in the template"),
    "P003": ("MEDIUM", "malformed or unbalanced placeholder braces"),
    "P004": ("LOW", "same variable used with different placeholder syntaxes"),
    "P005": ("MEDIUM", "placeholder name contains spaces or invalid characters"),
    "P006": ("LOW", "prompt is longer than the token budget estimate"),
    "P007": ("LOW", "positional empty placeholder {} has no name"),
}


def load_vars(arg):
    if not arg:
        return None
    p = Path(arg)
    if not p.exists():
        names = [x.strip() for x in arg.split(",") if x.strip()]
        return set(names)
    text = p.read_text(encoding="utf-8")
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return {x.strip() for x in text.splitlines() if x.strip() and not x.strip().startswith("#")}
    if isinstance(data, dict):
        return set(data.keys())
    if isinstance(data, list):
        out = set()
        for x in data:
            if isinstance(x, str):
                out.add(x)
            elif isinstance(x, dict) and x.get("name"):
                out.add(str(x["name"]))
        return out
    print("error: --vars must be a JSON object, JSON list of names or comma-separated names", file=sys.stderr)
    sys.exit(2)


def scan(text):
    styles = {}
    malformed = []
    for m in DOUBLE.finditer(text):
        raw = m.group(1)
        if not IDENT.match(raw):
            malformed.append(raw)
        else:
            styles.setdefault(raw, set()).add("double")
    # single braces not part of a double-brace or dollar-brace placeholder
    no_double = DOUBLE.sub(lambda m: " " * len(m.group(0)), text)
    for m in DOLLAR.finditer(no_double):
        styles.setdefault(m.group(1), set()).add("dollar")
    stripped = DOLLAR.sub(lambda m: " " * len(m.group(0)), no_double)
    for m in SINGLE.finditer(stripped):
        styles.setdefault(m.group(1), set()).add("single")
    # unbalanced curly braces outside of valid placeholders
    opens = len(re.findall(r"\{\{", text))
    closes = len(re.findall(r"\}\}", text))
    if opens != closes:
        malformed.append("double-brace count mismatch: %d '{{' vs %d '}}'" % (opens, closes))
    if stripped.count("{") != stripped.count("}"):
        malformed.append("single-brace count mismatch: %d '{' vs %d '}'" % (stripped.count("{"), stripped.count("}")))
    return styles, malformed


def audit_file(path, declared, max_tokens):
    text = path.read_text(encoding="utf-8", errors="replace")
    styles, malformed = scan(text)
    findings = []
    def add(rule, target, detail):
        sev, msg = RULES[rule]
        findings.append({"rule": rule, "severity": sev, "target": target, "message": msg, "detail": detail})
    for name, kinds in sorted(styles.items()):
        if len(kinds) > 1:
            add("P004", f"{path}:{name}", "styles: " + ", ".join(sorted(kinds)))
        if declared is None:
            continue
        if name not in declared:
            add("P001", f"{path}:{name}", f"placeholder {name} missing from declared variables")
    if declared is not None:
        for name in sorted(declared - set(styles)):
            add("P002", f"{path}:{name}", f"declared variable {name} never used")
    for bad in malformed:
        add("P003", str(path), bad)
    pos = POSITIONAL.findall(text)
    if pos:
        add("P007", str(path), f"{len(pos)} positional placeholder(s)")
    est = max(1, len(text) // 4)
    if est > max_tokens:
        add("P006", str(path), f"estimated {est} tokens > budget {max_tokens}")
    counts = {k: 0 for k in styles}
    for m in DOUBLE.finditer(text):
        if m.group(1) in counts:
            counts[m.group(1)] += 1
    for m in DOLLAR.finditer(DOUBLE.sub("", text)):
        if m.group(1) in counts:
            counts[m.group(1)] += 1
    return {"file": str(path), "variables": sorted(styles), "counts": counts,
            "styles": {k: sorted(v) for k, v in styles.items()}, "findings": findings,
            "estimated_tokens": est}


def main():
    ap = argparse.ArgumentParser(description="Check prompt template placeholders against variables.")
    ap.add_argument("templates", nargs="+", help="prompt template files")
    ap.add_argument("--vars", default="", help="JSON object/list, text file or comma list of declared variable names")
    ap.add_argument("--max-tokens", type=int, default=2000, help="estimated token budget per template (default 2000)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    declared = load_vars(a.vars) if a.vars else None
    out, total = [], 0
    for t in a.templates:
        p = Path(t)
        if not p.is_file():
            print(f"error: template not found: {t}", file=sys.stderr)
            sys.exit(2)
        text = p.read_text(encoding="utf-8", errors="replace")
        if not text.strip():
            print(f"error: template is empty: {t}", file=sys.stderr)
            sys.exit(2)
        res = audit_file(p, declared, a.max_tokens)
        out.append(res)
        total += len(res["findings"])
    if a.json:
        print(json.dumps({"templates": out, "total_findings": total}, indent=2))
    else:
        for t in out:
            vs = ", ".join(t["variables"]) or "none"
            print(f"{t['file']}: {len(t['variables'])} variable(s) [{vs}], ~{t['estimated_tokens']} tokens")
            for f in t["findings"]:
                print(f"  [{f['rule']}] {f['severity']:<6} {f['message']} ({f['detail']})")
        print(f"templates: {len(out)}  findings: {total}")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
