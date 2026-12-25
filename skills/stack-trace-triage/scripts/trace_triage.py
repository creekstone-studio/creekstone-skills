#!/usr/bin/env python3
"""Cluster and triage stack traces from logs (offline, stdlib only)."""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
TOKEN = re.compile(r"\b(?:ghp_|github_pat_|sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16})[A-Za-z0-9_-]*")
PY_FRAME = re.compile(r'File "([^"]+)", line (\d+), in (\S+)')
JS_FRAME = re.compile(r"at\s+(\S+)\s+\(([^()]+):(\d+):(\d+)\)")
JAVA_FRAME = re.compile(r"at\s+([\w.$]+)\.([\w$]+)\(([^:]+):(\d+)\)")
GO_FRAME = re.compile(r"^\s*([\w.$/]+)\(.*\)\s*$")
EXC = re.compile(r"^([A-Za-z_][\w.]*(?:Error|Exception|Failure|Panic))\s*:\s*(.*)$", re.M)
LIB = re.compile(r"(^|/)(?:usr/|lib/python|site-packages|node_modules|venv/|\.venv/|<frozen |jdk/|runtime/)", re.I)


def redact(s):
    return TOKEN.sub("[REDACTED_TOKEN]", EMAIL.sub("[REDACTED_EMAIL]", s))


def norm_path(p):
    p = re.sub(r"^.*?(?=(?:src|app|lib|pkg|tests?)/)", "", p.replace("\\", "/"))
    return redact(p)


def parse_frames(text):
    frames = []
    for line in text.splitlines():
        m = PY_FRAME.search(line)
        if m:
            frames.append(dict(file=norm_path(m.group(1)), line=int(m.group(2)), func=m.group(3), kind="py"))
            continue
        m = JS_FRAME.search(line)
        if m:
            frames.append(dict(file=norm_path(m.group(2)), line=int(m.group(3)), func=m.group(1), kind="js"))
            continue
        m = JAVA_FRAME.search(line)
        if m:
            frames.append(dict(file=norm_path(m.group(3)), line=int(m.group(4)), func=m.group(2), kind="java"))
    return frames


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("log", nargs="?", help="Log file, or '-' for stdin")
    ap.add_argument("--stdin", action="store_true", help="Read log from stdin")
    ap.add_argument("--max-clusters", type=int, default=10)
    ap.add_argument("--json", action="store_true", help="Emit structured JSON report")
    args = ap.parse_args()
    if args.stdin or args.log == "-":
        text = sys.stdin.read()
    elif args.log:
        try:
            text = Path(args.log).read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
    else:
        print("error: provide a log file, '-' or --stdin", file=sys.stderr)
        return 2
    frames = parse_frames(text)
    excs = [(m.group(1), redact(m.group(2).strip()[:160])) for m in EXC.finditer(text)]
    # State machine: accumulate frames until an exception line closes the trace
    clusters = defaultdict(lambda: dict(count=0, messages=Counter(), frames=Counter()))
    pending = []
    for line in text.splitlines():
        if line.startswith("Traceback (most recent call last):"):
            pending = []
            continue
        m = EXC.match(line.strip())
        if m:
            etype, msg = m.group(1), redact(m.group(2).strip()[:160])
            bframes = parse_frames("\n".join(pending))
            app_frames = [f for f in bframes if not LIB.search(f["file"])]
            top = app_frames[0] if app_frames else (bframes[0] if bframes else None)
            key = (etype, f"{top['file']}:{top['func']}" if top else "<no-frame>")
            c = clusters[key]
            c["count"] += 1
            c["messages"][msg] += 1
            if top:
                c["frames"][f"{top['file']}:{top['line']}:{top['func']}"] += 1
            pending = []
            continue
        if PY_FRAME.search(line) or JS_FRAME.search(line) or JAVA_FRAME.search(line):
            pending.append(line)
    out_clusters = []
    for (etype, topkey), c in sorted(clusters.items(), key=lambda kv: -kv[1]["count"])[:args.max_clusters]:
        out_clusters.append(dict(exception=etype, count=c["count"], top_frame=topkey,
                                 messages=[m for m, _ in c["messages"].most_common(3)],
                                 suspected_frames=[f for f, _ in c["frames"].most_common(3)]))
    findings = []
    if clusters:
        findings.append(dict(code="S001", severity="HIGH", message="Exception stack trace detected"))
    if sum(c["count"] for c in clusters.values()) >= 3:
        findings.append(dict(code="S002", severity="MEDIUM", message="Repeated exception pattern across log"))
    app_ratio = (sum(1 for f in frames if not LIB.search(f["file"])) / len(frames)) if frames else 0
    if frames and app_ratio < 0.2:
        findings.append(dict(code="S003", severity="LOW",
                             message="Most frames are library/runtime code; check dependency version"))
    hypotheses = []
    for c in out_clusters[:3]:
        hypotheses.append(f"Reproduce {c['exception']} at {c['top_frame']} with the exact input that triggered it")
        if c["messages"] and c["messages"][0]:
            hypotheses.append(f"Check the error message '{c['messages'][0][:100]}' against recent config or data changes")
    report = dict(frame_count=len(frames), exception_count=len(excs), clusters=out_clusters,
                  app_frame_ratio=round(app_ratio, 3), findings=findings, hypotheses=hypotheses)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Stack trace triage: {len(excs)} exceptions, {len(frames)} frames, {len(out_clusters)} clusters")
        for c in out_clusters:
            print(f"  x{c['count']} {c['exception']} @ {c['top_frame']}")
        for h in hypotheses:
            print(f"  - {h}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
