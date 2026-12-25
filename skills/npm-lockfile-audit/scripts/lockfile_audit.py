#!/usr/bin/env python3
"""Audit drift between package.json declarations and package-lock.json.

Supports lockfileVersion 1, 2 and 3. Read-only, offline, stdlib only.
Exit codes: 0 in sync, 1 drift found, 2 usage/input error.
"""
import argparse
import json
import re
import sys
from pathlib import Path

DECL_SECTIONS = ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies")


def parse_ver(v):
    m = re.match(r"^v?(\d+)\.(\d+)\.(\d+)(?:[-+].*)?$", str(v or "").strip())
    return tuple(int(x) for x in m.groups()) if m else None


def satisfies(version, spec):
    ver = parse_ver(version)
    if ver is None:
        return None
    spec = str(spec or "*").strip()
    if spec in ("*", "x", "latest", ""):
        return True
    for part in spec.split("||"):
        part = part.strip()
        ok = True
        for token in part.split():
            if token.startswith("^"):
                base = parse_ver(token[1:])
                if not base:
                    ok = False; break
                if base[0] > 0:
                    ok &= base <= ver < (base[0] + 1, 0, 0)
                elif base[1] > 0:
                    ok &= base <= ver < (0, base[1] + 1, 0)
                else:
                    ok &= base <= ver < (0, 0, base[2] + 1)
            elif token.startswith("~"):
                base = parse_ver(token[1:])
                ok &= bool(base) and base <= ver < (base[0], base[1] + 1, 0)
            elif token.startswith(">="):
                base = parse_ver(token[2:]); ok &= bool(base) and ver >= base
            elif token.startswith("<="):
                base = parse_ver(token[2:]); ok &= bool(base) and ver <= base
            elif token.startswith(">"):
                base = parse_ver(token[1:]); ok &= bool(base) and ver > base
            elif token.startswith("<"):
                base = parse_ver(token[1:]); ok &= bool(base) and ver < base
            elif token.startswith("="):
                base = parse_ver(token[1:]); ok &= bool(base) and ver == base
            else:
                base = parse_ver(token)
                ok &= bool(base) and ver == base
        if ok:
            return True
    return False


def lock_entries(lock):
    """Return dict name -> list of versions found in the lockfile."""
    out = {}
    if isinstance(lock.get("packages"), dict):
        for key, meta in lock["packages"].items():
            if not key:
                continue
            name = key.split("node_modules/")[-1]
            v = meta.get("version") if isinstance(meta, dict) else None
            if name and v:
                out.setdefault(name, set()).add(v)
    if isinstance(lock.get("dependencies"), dict):
        def walk(deps):
            for name, meta in deps.items():
                if isinstance(meta, dict) and meta.get("version"):
                    out.setdefault(name, set()).add(meta["version"])
                if isinstance(meta, dict) and isinstance(meta.get("dependencies"), dict):
                    walk(meta["dependencies"])
        walk(lock["dependencies"])
    return {k: sorted(v) for k, v in out.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".", help="directory containing package.json")
    ap.add_argument("--package", help="explicit package.json path")
    ap.add_argument("--lock", help="explicit package-lock.json path")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    root = Path(args.root)
    pj = Path(args.package) if args.package else root / "package.json"
    lj = Path(args.lock) if args.lock else root / "package-lock.json"
    try:
        pkg = json.loads(pj.read_text(encoding="utf-8-sig"))
        lock = json.loads(lj.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        print(f"cannot read inputs: {e}", file=sys.stderr)
        return 2
    declared = {}
    for sec in DECL_SECTIONS:
        for name, spec in (pkg.get(sec) or {}).items():
            declared.setdefault(name, spec)
    entries = lock_entries(lock)
    missing = sorted(n for n in declared if n not in entries)
    mismatched = []
    for name, spec in declared.items():
        if name not in entries:
            continue
        versions = entries[name]
        if not any(satisfies(v, spec) is True for v in versions):
            mismatched.append({"name": name, "spec": spec, "locked": versions})
    top = set((lock.get("packages") or {}).get("", {}).get("dependencies", {})) | \
          set((lock.get("packages") or {}).get("", {}).get("devDependencies", {})) | \
          set((lock.get("packages") or {}).get("", {}).get("optionalDependencies", {}))
    extraneous = sorted(top - set(declared)) if top else []
    duplicates = {n: v for n, v in entries.items() if len(v) > 1}
    issues = len(missing) + len(mismatched) + len(extraneous)
    out = {
        "package": str(pj), "lock": str(lj),
        "lockfileVersion": lock.get("lockfileVersion"),
        "declared": len(declared), "locked": len(entries),
        "missing_in_lock": missing, "version_mismatch": mismatched,
        "extraneous_in_lock": extraneous, "duplicate_versions": duplicates,
    }
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"declared={len(declared)} locked={len(entries)} lockfileVersion={lock.get('lockfileVersion')}")
        for k, label in [("missing_in_lock", "declared but not locked"),
                         ("version_mismatch", "locked version outside declared range"),
                         ("extraneous_in_lock", "locked top-level but not declared")]:
            if out[k]:
                print(f"{label}:")
                for x in out[k]:
                    print(f"  - {x}")
        if duplicates:
            print(f"duplicate versions ({len(duplicates)} packages): {', '.join(sorted(duplicates)[:8])}")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
