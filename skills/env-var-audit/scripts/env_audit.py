#!/usr/bin/env python3
"""Audit environment variables: code references vs .env.example / .env files.

Usage:
  python3 env_audit.py [--root DIR] [--example FILE] [--env FILE] [--json]
Exit codes: 0 = consistent, 1 = undocumented or missing keys found, 2 = usage error.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

CODE_EXT = {".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".go", ".rb", ".php", ".java", ".kt", ".sh", ".bash", ".rs", ".cs"}
SKIP_DIRS = {".git", "node_modules", "dist", "build", "vendor", ".venv", "venv", "__pycache__", ".next", "target", "coverage"}

PATTERNS = [
    re.compile(r"os\.environ\s*\[\s*['\"]([A-Z][A-Z0-9_]*)['\"]\s*\]"),
    re.compile(r"os\.environ\.get\s*\(\s*['\"]([A-Z][A-Z0-9_]*)['\"]"),
    re.compile(r"os\.getenv\s*\(\s*['\"]([A-Z][A-Z0-9_]*)['\"]"),
    re.compile(r"process\.env\.([A-Z][A-Z0-9_]*)"),
    re.compile(r"process\.env\s*\[\s*['\"]([A-Z][A-Z0-9_]*)['\"]\s*\]"),
    re.compile(r"os\.Getenv\s*\(\s*\"([A-Z][A-Z0-9_]*)\""),
    re.compile(r"ENV\s*\[\s*['\"]([A-Z][A-Z0-9_]*)['\"]\s*\]"),
    re.compile(r"Environment\.GetEnvironmentVariable\s*\(\s*\"([A-Z][A-Z0-9_]*)\""),
]
TEMPLATE_NAMES = [".env.example", ".env.sample", ".env.template", "env.example", ".env.dist"]


def parse_env_file(path):
    keys = {}
    if not path or not Path(path).exists():
        return keys
    for i, line in enumerate(Path(path).read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("export "):
            s = s[7:].strip()
        if "=" not in s:
            continue
        k, v = s.split("=", 1)
        k = k.strip()
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", k):
            keys[k] = {"line": i, "has_value": bool(v.strip())}
    return keys


def find_template(root):
    for name in TEMPLATE_NAMES:
        p = Path(root) / name
        if p.exists():
            return p
    return None


def scan_code(root):
    used = {}
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            fp = Path(dirpath) / f
            if fp.suffix.lower() not in CODE_EXT:
                continue
            try:
                if fp.stat().st_size > 512 * 1024:
                    continue
                text = fp.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for i, line in enumerate(text.splitlines(), 1):
                for rx in PATTERNS:
                    for m in rx.finditer(line):
                        key = m.group(1)
                        used.setdefault(key, []).append(f"{fp.relative_to(root)}:{i}")
    return used


def main():
    ap = argparse.ArgumentParser(description="Audit env var usage against templates.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--example", default="", help="template file (default: auto .env.example/.sample/.template)")
    ap.add_argument("--env", default="", help="actual .env file (default: <root>/.env if present)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    example_p = Path(args.example) if args.example else find_template(root)
    env_p = Path(args.env) if args.env else (root / ".env" if (root / ".env").exists() else None)
    if args.example and not example_p.exists():
        print(f"error: example file not found: {example_p}", file=sys.stderr)
        return 2

    example = parse_env_file(example_p)
    actual = parse_env_file(env_p)
    used = scan_code(root)

    missing_in_example = sorted(k for k in used if k not in example)
    unused_in_code = sorted(k for k in example if k not in used)
    empty_in_example = sorted(k for k, v in example.items() if not v["has_value"])
    missing_in_env = sorted(k for k in example if k not in actual) if actual else []
    extra_in_env = sorted(k for k in actual if k not in example) if actual else []

    result = {
        "root": str(root),
        "example": str(example_p) if example_p else None,
        "env": str(env_p) if env_p else None,
        "used_count": len(used),
        "example_count": len(example),
        "missing_in_example": [{"key": k, "used_at": used[k][:5]} for k in missing_in_example],
        "unused_in_code": unused_in_code,
        "empty_in_example": empty_in_example,
        "missing_in_env": missing_in_env,
        "extra_in_env": extra_in_env,
    }
    problems = len(missing_in_example) + (len(missing_in_env) if actual else 0)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"root: {root}")
        print(f"template: {example_p or 'none found'}  ({len(example)} keys)")
        print(f"code references: {len(used)} keys")
        if missing_in_example:
            print(f"\nUSED IN CODE, MISSING FROM TEMPLATE ({len(missing_in_example)}):")
            for k in missing_in_example:
                print(f"  - {k}  e.g. {used[k][0]}")
        if unused_in_code:
            print(f"\nIN TEMPLATE, NOT REFERENCED IN CODE ({len(unused_in_code)}):")
            for k in unused_in_code:
                print(f"  - {k}")
        if empty_in_example:
            print(f"\nTEMPLATE KEYS WITH EMPTY VALUES ({len(empty_in_example)}): {', '.join(empty_in_example[:10])}")
        if actual:
            if missing_in_env:
                print(f"\nIN TEMPLATE, MISSING FROM {env_p.name} ({len(missing_in_env)}): {', '.join(missing_in_env)}")
            if extra_in_env:
                print(f"\nIN {env_p.name}, NOT IN TEMPLATE ({len(extra_in_env)}): {', '.join(extra_in_env)}")
        if not problems:
            print("\nall code-referenced env vars are documented")
    return 1 if problems else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
