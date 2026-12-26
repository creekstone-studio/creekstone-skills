#!/usr/bin/env python3
"""Build a reading map of an unfamiliar repository for onboarding.

Walks the file tree offline and reports language mix, entry points,
configuration, docs, test locations and the most-imported local modules,
then prints a suggested reading order. Standard library only.
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", "vendor",
             ".mypy_cache", ".pytest_cache", ".idea", ".vscode", "coverage", "target", ".next"}
ENTRY_NAMES = {"main.py", "app.py", "manage.py", "wsgi.py", "asgi.py", "cli.py", "index.js", "index.ts",
               "server.js", "server.ts", "main.go", "main.rs", "main.ts", "main.js", "Program.cs"}
CONFIG_NAMES = {"package.json", "pyproject.toml", "requirements.txt", "Pipfile", "setup.py", "setup.cfg",
                "go.mod", "Cargo.toml", "Dockerfile", "docker-compose.yml", "docker-compose.yaml", "Makefile",
                ".env.example", "tsconfig.json", "settings.py", "config.py", "pom.xml", "build.gradle"}
LANG_BY_EXT = {".py": "Python", ".js": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript", ".jsx": "JavaScript",
               ".go": "Go", ".rs": "Rust", ".java": "Java", ".rb": "Ruby", ".php": "PHP", ".c": "C", ".cpp": "C++",
               ".cs": "C#", ".kt": "Kotlin", ".swift": "Swift", ".sh": "Shell"}
PY_IMPORT = re.compile(r"^\s*(?:from\s+([A-Za-z_][\w.]*)\s+import|import\s+([A-Za-z_][\w.]*))", re.M)
JS_IMPORT = re.compile(r"""(?:from\s+|import\s+|require\s*\(\s*)['"](\.{1,2}/[^'"]+)['"]""")
RULES = {
    "F001": ("LOW", "no README found"),
    "F002": ("LOW", "no obvious entry point file"),
    "F003": ("MEDIUM", "no tests directory or test files found"),
    "F004": ("LOW", "no manifest or build configuration found"),
}


def walk(root):
    files = []
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        if p.is_file():
            files.append(p)
    return files


def analyse(root, files):
    langs, entries, configs, docs, tests, manifests = Counter(), [], [], [], [], []
    sources = []
    for f in files:
        rel = f.relative_to(root).as_posix()
        low = f.name.lower()
        if f.suffix.lower() in LANG_BY_EXT:
            langs[LANG_BY_EXT[f.suffix.lower()]] += 1
            sources.append(f)
        if f.name in ENTRY_NAMES or re.fullmatch(r"(cmd/[^/]+/main\.go|src/main\.[a-z]+)", rel):
            entries.append(rel)
        if f.name in CONFIG_NAMES:
            configs.append(rel)
        if low.startswith("readme") or low.startswith("contributing") or low.startswith("architecture") \
                or (rel.startswith("docs/") and f.suffix == ".md"):
            docs.append(rel)
        if re.search(r"(^|/)(tests?|__tests__|spec)/", rel) or re.match(r"(test_.*\.py|.*_test\.(py|go)|.*\.(test|spec)\.[jt]sx?)$", f.name):
            tests.append(rel)
        if low in ("package.json", "pyproject.toml", "go.mod", "cargo.toml", "pom.xml", "requirements.txt"):
            manifests.append(rel)
    # local import counts
    local_index = {}
    for s in sources:
        rel = s.relative_to(root).with_suffix("").as_posix()
        local_index[rel] = s
        local_index.setdefault(s.stem, s)
    incoming = Counter()
    for s in sources:
        try:
            text = s.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if s.suffix == ".py":
            for m in PY_IMPORT.finditer(text):
                mod = m.group(1) or m.group(2)
                cands = []
                if mod.startswith("."):
                    depth = len(mod) - len(mod.lstrip("."))
                    parts = s.parent.relative_to(root).parts
                    base_dir = "/".join(parts[:max(0, len(parts) - depth + 1)]) if parts else ""
                    cands.append("/".join(x for x in (base_dir, mod.lstrip(".").replace(".", "/")) if x))
                else:
                    parts = mod.split(".")
                    for k in range(len(parts), 0, -1):
                        cands.append("/".join(parts[:k]))
                tgt = None
                for c in cands:
                    if c in local_index and local_index[c] != s:
                        tgt = local_index[c]
                        break
                if tgt is not None:
                    incoming[tgt.relative_to(root).as_posix()] += 1
        elif s.suffix in (".js", ".ts", ".jsx", ".tsx", ".mjs", ".cjs"):
            for m in JS_IMPORT.finditer(text):
                tgt = (s.parent / m.group(1)).resolve()
                for cand in (tgt, tgt.with_suffix(".ts"), tgt.with_suffix(".js"), tgt / "index.js", tgt / "index.ts"):
                    if cand.is_file() and cand != s.resolve():
                        try:
                            incoming[cand.relative_to(root.resolve()).as_posix()] += 1
                        except ValueError:
                            pass
                        break
    core = [{"module": k, "imported_by": v} for k, v in incoming.most_common(10)]
    return {"languages": dict(langs.most_common()), "files": len(files), "entries": sorted(entries),
            "configs": sorted(configs), "docs": sorted(docs), "tests": len(tests), "test_samples": sorted(tests)[:5],
            "manifests": sorted(manifests), "core_modules": core}


def build_plan(info):
    steps = []
    if info["docs"]:
        steps.append(("Read the docs", info["docs"][:3]))
    if info["configs"] or info["manifests"]:
        steps.append(("Inspect configuration", (info["manifests"] + [c for c in info["configs"] if c not in info["manifests"]])[:5]))
    if info["entries"]:
        steps.append(("Trace entry points", info["entries"][:5]))
    if info["core_modules"]:
        steps.append(("Study the most-imported modules", [f"{m['module']} (imported {m['imported_by']}x)" for m in info["core_modules"]]))
    if info["tests"]:
        steps.append(("Run and read the tests", info["test_samples"]))
    return steps


def findings_for(info):
    out = []
    def add(rule, detail=""):
        sev, msg = RULES[rule]
        out.append({"rule": rule, "severity": sev, "message": msg, "detail": detail})
    if not info["docs"]:
        add("F001")
    if not info["entries"]:
        add("F002")
    if info["tests"] == 0:
        add("F003")
    if not info["manifests"] and not info["configs"]:
        add("F004")
    return out


def main():
    ap = argparse.ArgumentParser(description="Generate an onboarding reading map for a repository.")
    ap.add_argument("root", nargs="?", default=".", help="repository root")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    root = Path(a.root).resolve()
    if not root.is_dir():
        print(f"error: not a directory: {a.root}", file=sys.stderr)
        sys.exit(2)
    files = walk(root)
    if not files:
        print(f"error: no files under {root}", file=sys.stderr)
        sys.exit(2)
    info = analyse(root, files)
    info["reading_order"] = [{"step": s, "items": items} for s, items in build_plan(info)]
    findings = findings_for(info)
    info["findings"] = findings
    if a.json:
        print(json.dumps(info, indent=2))
    else:
        print(f"repo: {root.name}  files: {info['files']}  languages: " +
              ", ".join(f"{k}({v})" for k, v in info["languages"].items()))
        for i, step in enumerate(info["reading_order"], 1):
            print(f"{i}. {step['step']}:")
            for it in step["items"]:
                print(f"   - {it}")
        for f in findings:
            extra = f" ({f['detail']})" if f.get("detail") else ""
            print(f"[{f['rule']}] {f['severity']:<6} {f['message']}{extra}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
