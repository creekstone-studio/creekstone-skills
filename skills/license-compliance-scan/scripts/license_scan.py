#!/usr/bin/env python3
"""Scan installed Python/Node dependency licenses against an allow/deny policy.

Read-only, offline, Python standard library only.
Exit codes: 0 no denied/unknown licenses, 1 policy violation, 2 usage/input error.
"""
import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_ALLOW = [
    "MIT", "ISC", "BSD-2-Clause", "BSD-3-Clause", "0BSD", "Apache-2.0",
    "Unlicense", "CC0-1.0", "Python-2.0", "PSF-2.0", "MPL-2.0", "Zlib", "X11",
]
DEFAULT_DENY = ["GPL-2.0", "GPL-3.0", "AGPL-1.0", "AGPL-3.0", "SSPL-1.0", "Commons-Clause"]


def norm(s):
    s = re.sub(r"\s*\([^)]*\)$", "", str(s or "").strip())
    s = s.replace(" (MIT OR Apache-2.0)", "").strip()
    return s or "UNKNOWN"


def classify(license_name, allow, deny):
    l = norm(license_name)
    low = l.lower()
    if l in allow or any(a.lower() == low for a in allow):
        return "allowed", l
    for d in deny:
        if d.lower() in low or low in d.lower() and len(low) > 2:
            return "denied", l
    if " OR " in str(license_name):
        parts = [norm(x) for x in str(license_name).split(" OR ")]
        if any(p in allow for p in parts):
            return "allowed", l
    return "unknown", l


def scan_node(root):
    found = []
    nm = root / "node_modules"
    if nm.is_dir():
        for pkg in sorted(nm.glob("*")):
            meta = pkg / "package.json"
            if pkg.name.startswith("@"):
                for sub in sorted(pkg.glob("*")):
                    f2 = sub / "package.json"
                    if f2.is_file():
                        _add_node(f2, found)
            elif meta.is_file():
                _add_node(meta, found)
    lock = root / "package-lock.json"
    if lock.is_file():
        try:
            data = json.loads(lock.read_text(encoding="utf-8"))
        except ValueError:
            data = {}
        for key, meta in (data.get("packages") or {}).items():
            if key.startswith("node_modules/") and isinstance(meta, dict) and meta.get("license"):
                found.append({"ecosystem": "node", "name": key.split("node_modules/")[-1],
                              "version": meta.get("version"), "license": str(meta["license"])})
    return found


def _add_node(path, found):
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    lic = d.get("license")
    if isinstance(lic, dict):
        lic = lic.get("type")
    if lic:
        found.append({"ecosystem": "node", "name": d.get("name") or path.parent.name,
                      "version": d.get("version"), "license": str(lic)})


def scan_python(root):
    found = []
    for meta in sorted(root.glob("*.dist-info/METADATA")):
        lic = ""
        for line in meta.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("License:"):
                lic = line.split(":", 1)[1].strip()
            elif line.startswith("Classifier: License ::"):
                lic = line.split("::")[-1].strip()
        if lic and len(lic) < 120:
            found.append({"ecosystem": "python", "name": meta.parent.name.split("-")[0],
                          "version": None, "license": lic})
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".", help="project root")
    ap.add_argument("--allow", help="comma-separated extra allowed licenses")
    ap.add_argument("--deny", help="comma-separated extra denied licenses")
    ap.add_argument("--allow-unknown", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    root = Path(args.root)
    if not root.is_dir():
        print(f"not a directory: {root}", file=sys.stderr)
        return 2
    allow = DEFAULT_ALLOW + [x.strip() for x in (args.allow or "").split(",") if x.strip()]
    deny = DEFAULT_DENY + [x.strip() for x in (args.deny or "").split(",") if x.strip()]
    raw = scan_node(root) + scan_python(root)
    seen = set()
    rows = []
    for item in raw:
        status, normed = classify(item["license"], allow, deny)
        item["license"] = normed
        item["status"] = status
        key = (item["ecosystem"], item["name"], item["version"], normed)
        if key not in seen:
            seen.add(key)
            rows.append(item)
    denied = [r for r in rows if r["status"] == "denied"]
    unknown = [r for r in rows if r["status"] == "unknown"]
    allowed = [r for r in rows if r["status"] == "allowed"]
    out = {
        "root": str(root), "total": len(rows),
        "summary": {"allowed": len(allowed), "denied": len(denied), "unknown": len(unknown)},
        "denied": denied, "unknown": unknown, "allowed": allowed,
    }
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"scanned={len(rows)} allowed={len(allowed)} denied={len(denied)} unknown={len(unknown)}")
        for status, items in (("DENIED", denied), ("UNKNOWN", unknown)):
            if items:
                print(status + ":")
                for r in items:
                    print(f"  - {r['ecosystem']}:{r['name']} {r['license']}")
    return 1 if denied or (unknown and not args.allow_unknown) else 0


if __name__ == "__main__":
    sys.exit(main())
