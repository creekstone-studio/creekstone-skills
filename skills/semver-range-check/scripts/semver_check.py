#!/usr/bin/env python3
"""Check SemVer versions against npm-style ranges and pick the highest match.

Read-only, offline, Python standard library only.
Exit codes: 0 version satisfies range, 1 does not satisfy, 2 bad input.
"""
import argparse
import itertools
import json
import re
import sys

VER_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$")
CMP_RE = re.compile(r"^(>=|<=|>|<|=|\^|~)?\s*v?(\d+)(?:\.(\d+))?(?:\.(\d+))?(?:-([0-9A-Za-z.-]+))?")


def parse(v):
    m = VER_RE.match(str(v or "").strip())
    if not m:
        return None
    major, minor, patch = (int(m.group(i)) for i in (1, 2, 3))
    pre = m.group(4)
    pre_key = tuple((0, int(x)) if x.isdigit() else (1, x) for x in pre.split(".")) if pre else ()
    return (major, minor, patch, pre_key, bool(pre))


def cmp_ver(a, b):
    if a[:3] != b[:3]:
        return -1 if a[:3] < b[:3] else 1
    if a[4] != b[4]:
        return 1 if a[4] else -1  # release > prerelease
    return -1 if a[3] < b[3] else (1 if a[3] > b[3] else 0)


def parse_comparator(token):
    m = CMP_RE.match(token.strip())
    if not m:
        return None
    op = m.group(1) or "="
    major = int(m.group(2))
    minor = int(m.group(3)) if m.group(3) is not None else None
    patch = int(m.group(4)) if m.group(4) is not None else None
    pre = m.group(5)
    if op in ("^", "~"):
        patch = patch or 0
        minor = minor if minor is not None else 0
        if op == "^":
            if major > 0:
                upper = (major + 1, 0, 0, (), False)
            elif minor > 0:
                upper = (0, minor + 1, 0, (), False)
            else:
                upper = (0, 0, patch + 1, (), False)
        else:
            upper = (major, minor + 1, 0, (), False)
        return (op, (major, minor, patch, tuple((0, int(x)) if x.isdigit() else (1, x) for x in pre.split(".")) if pre else (), bool(pre)), upper)
    if op == "=" and minor is None:
        return (">=", (major, 0, 0, (), False), (major + 1, 0, 0, (), False))
    if op == "=" and patch is None:
        return (">=", (major, minor, 0, (), False), (major, minor + 1, 0, (), False))
    base = (major, minor if minor is not None else 0, patch if patch is not None else 0,
            tuple((0, int(x)) if x.isdigit() else (1, x) for x in pre.split(".")) if pre else (), bool(pre))
    return (op, base, None)


def satisfies(version, spec):
    v = parse(version)
    if v is None:
        return None
    spec = str(spec or "").strip()
    if spec in ("", "*", "x", "X", "latest"):
        return True
    for or_part in spec.split("||"):
        comps = [parse_comparator(t) for t in or_part.split()]
        if any(c is None for c in comps):
            return None
        ok = True
        for op, base, upper in comps:
            if op == ">":
                ok &= cmp_ver(v, base) > 0
            elif op == ">=":
                ok &= cmp_ver(v, base) >= 0
            elif op == "<":
                ok &= cmp_ver(v, base) < 0
            elif op == "<=":
                ok &= cmp_ver(v, base) <= 0
            elif op == "=":
                ok &= cmp_ver(v, base) == 0
            elif op in ("^", "~"):
                ok &= cmp_ver(v, base) >= 0 and cmp_ver(v, upper) < 0
        if v[4]:  # prerelease needs an explicit opt-in comparator in the same tuple
            allowed = any(c[1][4] and c[1][:3] == v[:3] for c in comps)
            ok &= allowed
        if ok:
            return True
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("version", nargs="?", help="version to test")
    ap.add_argument("range", nargs="?", help="range expression")
    ap.add_argument("--versions", nargs="*", default=[], help="choose the highest matching version from a list")
    ap.add_argument("--range", dest="range_opt", help="range expression to use with --versions")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.versions:
        spec = args.range_opt or args.range
        if not spec:
            ap.error("--versions requires --range")
        valid = [(v, parse(v)) for v in args.versions]
        if any(p is None for _, p in valid):
            print("invalid version in --versions", file=sys.stderr)
            return 2
        matched = [v for v, p in valid if satisfies(v, spec) is True]
        best = max(matched, key=lambda v: parse(v)) if matched else None
        out = {"range": spec, "candidates": len(args.versions),
               "matched": matched, "highest": best, "satisfies": bool(matched)}
        if args.json:
            print(json.dumps(out, indent=2))
        else:
            print(f"range={spec} candidates={len(args.versions)} matched={len(matched)} highest={best}")
            for v in matched:
                print("  - " + v)
        return 0 if matched else 1
    spec = args.range_opt or args.range
    if not args.version or not spec:
        ap.error("provide VERSION RANGE or --versions V1 V2 ... --range RANGE")
    res = satisfies(args.version, spec)
    if res is None:
        print("invalid version or range expression", file=sys.stderr)
        return 2
    out = {"version": args.version, "range": spec, "satisfies": res}
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"{args.version} {'SATISFIES' if res else 'DOES NOT SATISFY'} {args.range}")
    return 0 if res else 1


if __name__ == "__main__":
    sys.exit(main())
