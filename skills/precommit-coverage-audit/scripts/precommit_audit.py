#!/usr/bin/env python3
"""Audit pre-commit hook coverage across local hooks, shared config and project scripts."""
import argparse
import json
import os
import re
import stat
import sys
from pathlib import Path

CATEGORIES = {
    "lint": re.compile(r"\b(ruff|flake8|eslint|pylint|golangci|clippy|lint|check)\b", re.I),
    "format": re.compile(r"\b(black|prettier|gofmt|autopep8|isort|format)\b", re.I),
    "secret": re.compile(r"\b(gitleaks|detect-secrets|trufflehog|secret|credential)\b", re.I),
    "test": re.compile(r"\b(pytest|jest|vitest|go test|cargo test|unittest|test)\b", re.I),
    "typecheck": re.compile(r"\b(mypy|pyright|tsc|typecheck|type-check)\b", re.I),
}

def read(p):
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".", help="Repository root")
    ap.add_argument("--json", action="store_true", help="Emit structured JSON report")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    sources = []
    precommit = root / ".git" / "hooks" / "pre-commit"
    if precommit.is_file():
        body = read(precommit)
        sources.append("local:.git/hooks/pre-commit")
        if not (precommit.stat().st_mode & stat.S_IXUSR):
            sources.append("local:not-executable")
    shared = root / ".pre-commit-config.yaml"
    if not shared.is_file():
        shared = root / ".pre-commit-config.yml"
    if shared.is_file():
        sources.append("shared:" + shared.name)
    pkg = read(root / "package.json")
    if pkg:
        sources.append("package.json")
    mk = read(root / "Makefile")
    if mk:
        sources.append("Makefile")
    pyproj = read(root / "pyproject.toml")
    if pyproj:
        sources.append("pyproject.toml")

    hook_text = "\n".join([read(x) for x in (shared, precommit) if x.is_file()])
    script_text = "\n".join(x for x in (pkg, mk, pyproj) if x)
    covered = {cat: bool(rx.search(hook_text) or rx.search(script_text)) for cat, rx in CATEGORIES.items()}
    coverage = round(100 * sum(covered.values()) / len(covered), 1)
    findings = []
    if not shared.is_file():
        findings.append(dict(code="P001", severity="HIGH", message="No shared .pre-commit-config.yaml; hooks are not portable to teammates"))
    if precommit.is_file() and not (precommit.stat().st_mode & stat.S_IXUSR):
        findings.append(dict(code="P002", severity="HIGH", message="Local pre-commit hook is not executable"))
    for cat, ok in covered.items():
        if not ok:
            sev = "HIGH" if cat == "secret" else "MEDIUM"
            findings.append(dict(code="P003", severity=sev, category=cat,
                                 message=f"No {cat} guard detected in hooks or project scripts"))
    if not findings:
        pass
    recommended = [
        "repos:",
        "  - repo: https://github.com/pre-commit/pre-commit-hooks",
        "    hooks:",
        "      - id: trailing-whitespace",
        "      - id: check-yaml",
        "  - repo: https://github.com/gitleaks/gitleaks",
        "    hooks:",
        "      - id: gitleaks",
    ]
    report = dict(coverage_percent=coverage, covered=sorted(k for k, v in covered.items() if v),
                  missing=sorted(k for k, v in covered.items() if not v),
                  sources=sources, findings=findings, recommended_starter=recommended)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Pre-commit coverage: {coverage}% | covered={','.join(report['covered']) or '-'} | missing={','.join(report['missing']) or '-'}")
        for f in findings:
            print(f"  [{f['severity']}] {f['code']}: {f['message']}")
    return 0 if coverage == 100 and not findings else 1


if __name__ == "__main__":
    sys.exit(main())
