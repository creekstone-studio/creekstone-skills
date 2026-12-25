#!/usr/bin/env python3
"""yaml-config-check: indentation-based YAML syntax and risky-setting audit (stdlib only)."""
import argparse
import json
import re
import sys
from pathlib import Path

KEY_RE = re.compile(r"^([A-Za-z0-9_.\-/\"'][^\n:]*?)\s*:\s*(.*)$")
RISK_TRUE = {"debug", "verbose", "trace", "allow_all", "permissive"}
RISK_FALSE = {"verify_ssl", "ssl_verify", "tls_verify", "verify_tls", "strict_ssl", "validate_certs"}


def strip_comment(line):
    quote = None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote and (i == 0 or line[i - 1] != "\\"):
                quote = None
        elif ch in ("'", '"'):
            quote = ch
        elif ch == "#" and (i == 0 or line[i - 1].isspace()):
            return line[:i].rstrip()
    return line.rstrip()


def unquote(s):
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in ("'", '"'):
        return s[1:-1]
    return s


def scalar(s):
    s = unquote(s)
    low = s.lower()
    if low in ("true", "yes", "on"):
        return True
    if low in ("false", "no", "off"):
        return False
    if low in ("null", "~", ""):
        return None
    if re.match(r"^[+-]?\d+$", s):
        return int(s)
    if re.match(r"^[+-]?\d+\.\d+$", s):
        return float(s)
    return s


def check_quotes(text):
    for q in ("'", '"'):
        if text.count(q) % 2 == 1:
            return q
    return None


def parse(text, findings):
    root = {}
    # stack entries: [indent, container_or_None, parent_container, parent_key]
    stack = [[-1, root, None, None]]
    entries = 0
    for lineno, raw in enumerate(text.splitlines(), start=1):
        if "\t" in raw[:len(raw) - len(raw.lstrip(" \t"))]:
            findings.append(dict(code="Y001", severity="HIGH", line=lineno,
                                 message="tab character used for indentation"))
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if "\t" in raw[:len(raw) - len(raw.lstrip(" \t"))]:
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        body = strip_comment(raw.strip())
        if not body:
            continue
        entries += 1
        q = check_quotes(body)
        if q:
            findings.append(dict(code="Y003", severity="HIGH", line=lineno,
                                 message=f"unclosed {q} quote"))
            continue
        while len(stack) > 1 and indent < stack[-1][0]:
            stack.pop()
        top = stack[-1]
        if top[1] is None and indent < top[0]:
            stack.pop()
            top = stack[-1]

        if body.startswith("- ") or body == "-":
            item = body[2:].strip() if body.startswith("- ") else ""
            # Ensure a list exists under the pending key
            if top[1] is None:
                lst = []
                if isinstance(top[2], dict):
                    top[2][top[3]] = lst
                elif isinstance(top[2], list):
                    top[2].append(lst)
                top[1] = lst
                top[0] = indent
            if not isinstance(top[1], list):
                findings.append(dict(code="Y001", severity="HIGH", line=lineno,
                                     message="sequence item at unexpected indentation"))
                continue
            km = KEY_RE.match(item) if item else None
            if km:
                d = {}
                top[1].append(d)
                k, v = unquote(km.group(1)), km.group(2).strip()
                if k in d:
                    findings.append(dict(code="Y002", severity="HIGH", line=lineno,
                                         message=f"duplicate key {k!r}"))
                d[k] = scalar(v)
                if not v:
                    stack.append([indent + 2, None, d, k])
                else:
                    audit_value(k, d[k], lineno, findings)
            else:
                top[1].append(scalar(item))
            continue

        km = KEY_RE.match(body)
        if not km:
            findings.append(dict(code="Y007", severity="HIGH", line=lineno,
                                 message=f"cannot parse mapping entry: {body[:60]!r}"))
            continue
        key, val = unquote(km.group(1)), km.group(2).strip()
        container = top[1]
        if container is None:
            container = {}
            if isinstance(top[2], dict):
                top[2][top[3]] = container
            elif isinstance(top[2], list):
                top[2].append(container)
            top[1] = container
            top[0] = indent
        if not isinstance(container, dict):
            findings.append(dict(code="Y001", severity="HIGH", line=lineno,
                                 message=f"mapping key {key!r} under a sequence"))
            continue
        if key in container:
            findings.append(dict(code="Y002", severity="HIGH", line=lineno,
                                 message=f"duplicate key {key!r}"))
        container[key] = scalar(val)
        if not val:
            stack.append([indent, None, container, key])
        else:
            audit_value(key, container[key], lineno, findings)
    if entries == 0:
        findings.append(dict(code="Y006", severity="MEDIUM", line=0, message="empty YAML document"))
    return root


def audit_value(key, val, lineno, findings):
    k = str(key).lower()
    if k in RISK_TRUE and val is True:
        findings.append(dict(code="Y004", severity="HIGH", line=lineno,
                             message=f"debug-style flag {key!r} enabled"))
    if k in RISK_FALSE and val is False:
        findings.append(dict(code="Y004", severity="HIGH", line=lineno,
                             message=f"certificate verification disabled via {key!r}"))
    if k in ("host", "bind", "bind_address") and val == "0.0.0.0":
        findings.append(dict(code="Y004", severity="MEDIUM", line=lineno,
                             message=f"{key!r} binds all interfaces (0.0.0.0)"))
    if k == "image" and isinstance(val, str) and val.endswith(":latest"):
        findings.append(dict(code="Y005", severity="MEDIUM", line=lineno,
                             message=f"floating image tag in {val!r}"))


def main():
    ap = argparse.ArgumentParser(description="Check YAML indentation, duplicate keys and risky settings.")
    ap.add_argument("source", help="YAML file path, or '-' for stdin")
    ap.add_argument("--json", action="store_true", help="emit structured findings and parsed tree")
    args = ap.parse_args()
    try:
        text = sys.stdin.read() if args.source == "-" else Path(args.source).read_text(encoding="utf-8-sig")
        label = "<stdin>" if args.source == "-" else Path(args.source).name
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    findings = []
    tree = parse(text, findings)
    findings.sort(key=lambda f: (f["line"], f["code"]))
    if args.json:
        print(json.dumps({"source": label, "parsed": tree, "findings": findings},
                         ensure_ascii=False, indent=2))
    else:
        for f in findings:
            print(f"line {f['line']}: [{f['code']}] {f['message']}")
        if not findings:
            print(f"{label}: no findings")
    return 0 if not findings else (2 if any(f["code"] == "Y003" for f in findings) else 1)


if __name__ == "__main__":
    sys.exit(main())
