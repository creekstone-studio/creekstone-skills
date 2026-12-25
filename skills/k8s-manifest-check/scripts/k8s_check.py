#!/usr/bin/env python3
"""k8s-manifest-check: offline security baseline for Kubernetes YAML manifests (stdlib only)."""
import argparse
import json
import re
import sys
from pathlib import Path

KEY_RE = re.compile(r"^([A-Za-z0-9_.\-/]+)\s*:\s*(.*)$")
WORKLOADS = {"Deployment", "StatefulSet", "DaemonSet", "Job", "CronJob", "Pod"}
DANGEROUS_CAPS = {"SYS_ADMIN", "ALL", "NET_ADMIN", "SYS_PTRACE"}


def scalar(s):
    s = s.strip().strip('"').strip("'")
    if s.lower() in ("true", "false"):
        return s.lower() == "true"
    return s


def parse_yaml(text):
    clean = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#") or line.strip() == "---":
            continue
        clean.append((lineno, len(line) - len(line.lstrip(" ")), line.strip()))
    root = {}
    stack = [(-1, root)]

    def assign(parent, key, val, idx, indent):
        val = val.strip()
        if val == "":
            nxt = clean[idx + 1] if idx + 1 < len(clean) else None
            is_list = bool(nxt and nxt[1] > indent and nxt[2].startswith("- "))
            child = [] if is_list else {}
            parent[key] = child
            stack.append((indent, child))
        elif val.startswith("[") and val.endswith("]"):
            parent[key] = [scalar(x) for x in val[1:-1].split(",") if x.strip()]
        else:
            parent[key] = scalar(val)

    for idx, (lineno, indent, body) in enumerate(clean):
        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        if body.startswith("- "):
            rest = body[2:].strip()
            m = KEY_RE.match(rest)
            if m and isinstance(parent, list):
                item = {}
                parent.append(item)
                assign(item, m.group(1), m.group(2), idx, indent)
                stack.append((indent, item))
            elif isinstance(parent, list):
                parent.append(scalar(rest))
            continue
        m = KEY_RE.match(body)
        if m:
            assign(parent, m.group(1), m.group(2), idx, indent)
    return root


def as_list(v):
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


def check_doc(doc, name, index):
    findings = []
    label = f"{name}#{index}"
    add = lambda c, s, m: findings.append(dict(code=c, severity=s, file=label, message=m))
    if not isinstance(doc, dict):
        add("K000", "HIGH", "document is not a mapping")
        return findings
    kind = str(doc.get("kind", ""))
    meta = doc.get("metadata") if isinstance(doc.get("metadata"), dict) else {}
    owner = f"{kind}/{meta.get('name', 'unnamed')}"
    if not kind or not doc.get("apiVersion"):
        add("K000", "HIGH", "missing apiVersion or kind")
    if kind == "Secret":
        if isinstance(doc.get("stringData"), dict) and doc["stringData"]:
            add("K010", "HIGH", f"{owner} uses plaintext stringData in Secret")
        return findings
    if kind not in WORKLOADS:
        return findings
    spec = doc.get("spec") if isinstance(doc.get("spec"), dict) else {}
    if kind == "CronJob":
        job = spec.get("jobTemplate", {}).get("spec", {}) if isinstance(spec.get("jobTemplate"), dict) else {}
        template = job.get("template", {}) if isinstance(job.get("template"), dict) else {}
    elif kind == "Pod":
        template = doc
    else:
        template = spec.get("template", {}) if isinstance(spec.get("template"), dict) else {}
    pod = template.get("spec", {}) if isinstance(template.get("spec"), dict) else {}
    if pod.get("hostNetwork") is True or pod.get("hostPID") is True or pod.get("hostIPC") is True:
        add("K002", "HIGH", f"{owner} shares host network/PID/IPC namespace")
    if "volumes" in pod:
        for vol in as_list(pod["volumes"]):
            if isinstance(vol, dict) and isinstance(vol.get("hostPath"), dict):
                add("K008", "HIGH", f"{owner} mounts hostPath volume {vol.get('name', '')}")
    containers = [(c, "container") for c in as_list(pod.get("containers"))] + \
                 [(c, "initContainer") for c in as_list(pod.get("initContainers"))]
    if not containers:
        add("K000", "HIGH", f"{owner} has no containers")
    for c, role in containers:
        if not isinstance(c, dict):
            continue
        cname = f"{owner}:{c.get('name', '?')}"
        img = str(c.get("image") or "")
        if img.endswith(":latest") or (img and ":" not in img.rsplit("/", 1)[-1] and "@" not in img):
            add("K003", "HIGH", f"{cname} uses floating or untagged image {img!r}")
        sec = c.get("securityContext") if isinstance(c.get("securityContext"), dict) else {}
        if sec.get("privileged") is True:
            add("K001", "HIGH", f"{cname} runs privileged")
        if sec.get("allowPrivilegeEscalation") is True:
            add("K007", "HIGH", f"{cname} allows privilege escalation")
        if str(sec.get("runAsUser")) == "0" or sec.get("runAsNonRoot") is False:
            add("K006", "HIGH", f"{cname} runs as root")
        caps = sec.get("capabilities") if isinstance(sec.get("capabilities"), dict) else {}
        for cap in as_list(caps.get("add")):
            if str(cap).upper() in DANGEROUS_CAPS:
                add("K012", "HIGH", f"{cname} adds dangerous capability {cap}")
        res = c.get("resources") if isinstance(c.get("resources"), dict) else {}
        if not isinstance(res.get("limits"), dict) or not res["limits"]:
            add("K004", "MEDIUM", f"{cname} has no resource limits")
        if role == "container" and kind in ("Deployment", "StatefulSet", "DaemonSet"):
            if not isinstance(c.get("livenessProbe"), dict) and not isinstance(c.get("readinessProbe"), dict):
                add("K005", "LOW", f"{cname} has no liveness or readiness probe")
    return findings


def main():
    ap = argparse.ArgumentParser(description="Offline Kubernetes manifest security baseline")
    ap.add_argument("paths", nargs="+", help="YAML manifest files or directories")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    files = []
    for p in args.paths:
        q = Path(p)
        if q.is_dir():
            files.extend(sorted(x for x in q.rglob("*") if x.is_file() and x.suffix.lower() in (".yaml", ".yml")))
        elif q.is_file():
            files.append(q)
        else:
            print(f"file not found: {p}", file=sys.stderr)
            return 2
    findings = []
    docs = 0
    for f in files:
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            print(f"read error: {e}", file=sys.stderr)
            return 2
        for i, chunk in enumerate(re.split(r"(?m)^---\s*$", text), 1):
            if not chunk.strip() or not re.search(r"^\s*[A-Za-z0-9_.\-/]+\s*:", chunk, re.M):
                continue
            docs += 1
            findings.extend(check_doc(parse_yaml(chunk), str(f), i))
    report = dict(files=len(files), documents=docs, findings=findings)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"files={report['files']} documents={docs} findings={len(findings)}")
        for x in findings:
            print(f"  [{x['severity']}] {x['code']} {x['file']} {x['message']}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
