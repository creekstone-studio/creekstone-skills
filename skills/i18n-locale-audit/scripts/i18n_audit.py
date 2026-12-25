#!/usr/bin/env python3
"""Audit JSON locale files: missing keys, extra keys, empty values, placeholder drift.

Usage:
  python3 i18n_audit.py <locale_dir_or_files...> [--base en.json] [--json]
Exit codes: 0 = clean, 1 = issues found, 2 = usage/parse error.
"""
import argparse
import json
import re
import sys
from pathlib import Path

PLACEHOLDER_RE = re.compile(r"\{[A-Za-z0-9_]+\}|%\([A-Za-z0-9_]+\)[sdif]|\{\{[A-Za-z0-9_]+\}\}|\$t\([A-Za-z0-9_.]+\)")


def flatten(obj, prefix=""):
    out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            key = f"{prefix}.{k}" if prefix else str(k)
            if isinstance(v, dict):
                out.update(flatten(v, key))
            else:
                out[key] = v
    else:
        out[prefix] = obj
    return out


def placeholders(val):
    return sorted(set(PLACEHOLDER_RE.findall(str(val))))


def load(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return flatten(data)


def main():
    ap = argparse.ArgumentParser(description="Audit JSON locale files against a base locale.")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--base", default="", help="base locale filename (e.g. en.json) or stem (e.g. en)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    files = []
    for p in args.paths:
        pp = Path(p)
        if pp.is_dir():
            files.extend(sorted(pp.glob("*.json")))
        elif pp.exists():
            files.append(pp)
        else:
            print(f"error: not found: {pp}", file=sys.stderr)
            return 2
    if not files:
        print("error: no .json locale files found", file=sys.stderr)
        return 2

    base_path = None
    if args.base:
        for f in files:
            if f.name == args.base or f.stem == args.base or f.name == args.base + ".json":
                base_path = f
    if base_path is None:
        for f in files:
            if f.stem.lower() in ("en", "en-us", "en_us", "base", "source"):
                base_path = f
                break
    if base_path is None:
        base_path = files[0]

    try:
        base_map = load(base_path)
    except Exception as exc:
        print(f"error: cannot parse {base_path}: {exc}", file=sys.stderr)
        return 2

    locales = {}
    total_issues = 0
    for f in files:
        if f == base_path:
            continue
        try:
            cur = load(f)
        except Exception as exc:
            print(f"error: cannot parse {f}: {exc}", file=sys.stderr)
            return 2
        missing = sorted(k for k in base_map if k not in cur)
        extra = sorted(k for k in cur if k not in base_map)
        empty = sorted(k for k, v in cur.items() if v is None or (isinstance(v, str) and not v.strip()))
        placeholder_drift = []
        for k in base_map:
            if k in cur:
                bp, cp = placeholders(base_map[k]), placeholders(cur[k])
                if bp != cp:
                    placeholder_drift.append({"key": k, "base": bp, "locale": cp})
        # duplicate keys cannot be seen after parse; empty base values are informational only
        issues = len(missing) + len(extra) + len(empty) + len(placeholder_drift)
        total_issues += issues
        locales[f.name] = {"keys": len(cur), "missing": missing, "extra": extra, "empty": empty,
                           "placeholder_drift": placeholder_drift, "issues": issues}

    result = {"base": base_path.name, "base_keys": len(base_map), "locales": locales, "total_issues": total_issues}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"base: {base_path.name} ({len(base_map)} keys)")
        for name, r in locales.items():
            print(f"\n{name}: {r['keys']} keys, {r['issues']} issue(s)")
            if r["missing"]:
                print(f"  missing ({len(r['missing'])}): {', '.join(r['missing'][:15])}{' ...' if len(r['missing']) > 15 else ''}")
            if r["extra"]:
                print(f"  extra ({len(r['extra'])}): {', '.join(r['extra'][:15])}{' ...' if len(r['extra']) > 15 else ''}")
            if r["empty"]:
                print(f"  empty ({len(r['empty'])}): {', '.join(r['empty'][:15])}")
            for d in r["placeholder_drift"][:10]:
                print(f"  placeholder mismatch: {d['key']} base={d['base']} locale={d['locale']}")
        print(f"\ntotal issues: {total_issues}")
    return 1 if total_issues else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
