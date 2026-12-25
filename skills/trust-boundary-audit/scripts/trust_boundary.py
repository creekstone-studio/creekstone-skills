#!/usr/bin/env python3
"""Map entrypoints, untrusted sources and dangerous sinks in local source/config (offline)."""
import argparse
import json
import re
import sys
from pathlib import Path

SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv", "build", "dist"}
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
TOKEN = re.compile(r"\b(?:ghp_|github_pat_|sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16})[A-Za-z0-9_-]*")
TEXT = {".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".java", ".rb", ".sh", ".env", ".yaml", ".yml", ".toml", ".json", ".html", "Dockerfile"}
ENTRY = re.compile(r"@(?:app|router|blueprint)\.(?:get|post|put|patch|delete|route)\(|app\.(?:get|post|put|delete)\(|router\.(?:get|post|put|delete)\(|@RequestMapping|http\.HandleFunc|express\(\)|createServer\(", re.I)
SOURCE = re.compile(r"\b(?:input\s*\(|sys\.argv|os\.environ|request\.(?:args|form|json|body|headers)|req\.body|req\.query|process\.env|document\.location|window\.location)\b")
SINK = re.compile(r"\b(?:eval\s*\(|exec\s*\(|subprocess\.(?:call|run|Popen)\(|os\.system\(|pickle\.load\(|yaml\.load\(|innerHTML\s*=|dangerouslySetInnerHTML|child_process\.(?:exec|spawn)\(|shell\s*=\s*True)\b")
NET = re.compile(r"\b(?:requests\.(?:get|post)|fetch\s*\(|urllib\.request\.urlopen|http\.Get\(|axios\.(?:get|post))\b")
CONFIG = re.compile(r"\b(?:DEBUG\s*=\s*True|ALLOWED_HOSTS\s*=\s*\[?\s*['\"]\*|CORS_ORIGIN_ALLOW_ALL\s*=\s*True|USER\s+root|chmod\s+777|0\.0\.0\.0/0)\b", re.I)


def redact(s):
    return TOKEN.sub("[REDACTED_TOKEN]", EMAIL.sub("[REDACTED_EMAIL]", s))


def scan(root):
    entrypoints, sources, sinks, nets, configs = [], [], [], [], []
    boundaries = []
    findings = []
    for p in sorted(root.rglob("*")):
        if any(part in SKIP for part in p.relative_to(root).parts) or not p.is_file():
            continue
        if p.suffix.lower() not in TEXT and p.name not in ("Dockerfile", ".env", ".env.example"):
            continue
        try:
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        rel = str(p.relative_to(root))
        file_sources, file_sinks = [], []
        for i, line in enumerate(lines, 1):
            s = redact(line.strip()[:160])
            if ENTRY.search(line):
                entrypoints.append(dict(file=rel, line=i, snippet=s))
            if SOURCE.search(line):
                sources.append(dict(file=rel, line=i, snippet=s))
                file_sources.append(i)
            if SINK.search(line):
                sinks.append(dict(file=rel, line=i, severity="HIGH", snippet=s))
                file_sinks.append(i)
                findings.append(dict(code="B001", severity="HIGH", file=rel, line=i,
                                     message="Untrusted input may reach a dangerous sink"))
            if NET.search(line):
                nets.append(dict(file=rel, line=i, snippet=s))
            if CONFIG.search(line):
                configs.append(dict(file=rel, line=i, snippet=s))
                findings.append(dict(code="B002", severity="HIGH", file=rel, line=i,
                                     message="Permissive security or debug configuration"))
        if file_sources and file_sinks:
            boundaries.append(dict(file=rel, source_lines=file_sources[:5], sink_lines=file_sinks[:5]))
    if sources and not entrypoints:
        findings.append(dict(code="B003", severity="MEDIUM", message="Untrusted sources found without a declared HTTP entrypoint"))
    return dict(entrypoints=entrypoints, sources=sources, sinks=sinks, outbound_network=nets,
                permissive_configs=configs, boundaries=boundaries, findings=findings)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".", help="Source root to inspect")
    ap.add_argument("--json", action="store_true", help="Emit structured JSON report")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    report = scan(root)
    report["checklist"] = [
        "Validate and normalize every untrusted source before use",
        "Replace eval/exec/pickle.load/yaml.load with safe parsers",
        "Confirm DEBUG, CORS and bind-address settings are production-safe",
    ]
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Trust boundary map: {len(report['entrypoints'])} entrypoints, "
              f"{len(report['sources'])} sources, {len(report['sinks'])} sinks, "
              f"{len(report['findings'])} findings")
        for f in report["findings"][:20]:
            loc = f"{f.get('file', '<project>')}:{f.get('line', '')}"
            print(f"  [{f['severity']}] {f['code']} {loc}: {f['message']}")
    return 1 if report["findings"] else 0


if __name__ == "__main__":
    sys.exit(main())
