#!/usr/bin/env python3
"""Flag risky settings in Kubernetes YAML manifests without a cluster.

Parses multi-document YAML as plain text (no PyYAML needed) and reports
image tags, privilege, host mounts, missing resource limits or probes,
root users, bare Pods and missing namespaces. Offline and read-only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

WORKLOADS = {"Deployment", "StatefulSet", "DaemonSet", "ReplicaSet", "Job", "CronJob", "Pod"}
IMAGE_RE = re.compile(r"^\s*-\s*name:\s*\S+|^\s*image:\s*(\S+)")
IMG_LINE = re.compile(r"^\s*image:\s*['\"]?([^\s'\"]+)", re.M)
KIND_RE = re.compile(r"^kind:\s*(\S+)", re.M)
NAME_RE = re.compile(r"^\s+name:\s*['\"]?([^\s'\"]+)", re.M)

RULES = {
    "K001": ("HIGH", "image uses :latest or an implicit latest tag"),
    "K002": ("HIGH", "privileged container"),
    "K003": ("HIGH", "hostPath volume mounted"),
    "K004": ("MEDIUM", "host namespace shared (hostNetwork/hostPID/hostIPC)"),
    "K005": ("MEDIUM", "containers without resource limits"),
    "K006": ("LOW", "workload without liveness/readiness probes"),
    "K007": ("MEDIUM", "container runs as root (runAsUser: 0 or runAsNonRoot: false)"),
    "K008": ("LOW", "workload has no explicit metadata.namespace"),
    "K009": ("MEDIUM", "bare Pod manifest; prefer a controller"),
}


def split_docs(text):
    docs = []
    for chunk in re.split(r"(?m)^---\s*$", text):
        lines = [l for l in chunk.splitlines() if l.strip() and not l.strip().startswith("#")]
        if lines:
            docs.append(chunk)
    return docs


def first_name(doc, kind):
    m = re.search(r"(?ms)^metadata:\s*\n((?:[ \t]+.*\n?)*)", doc)
    if m:
        n = re.search(r"^\s+name:\s*['\"]?([^\s'\"]+)", m.group(1), re.M)
        if n:
            return n.group(1)
    n = NAME_RE.search(doc)
    return n.group(1) if n else "?"


def audit_doc(i, doc):
    km = KIND_RE.search(doc)
    if not km:
        return None
    kind = km.group(1)
    name = first_name(doc, kind)
    target = f"{kind}/{name}"
    imm = re.search(r"(?m)^metadata:\s*\n((?:[ \t]+.*\n?)*)", doc)
    ns_ok = bool(imm and re.search(r"^\s+namespace:\s*\S+", imm.group(1), re.M))
    out = []
    def add(rule, evidence):
        sev, msg = RULES[rule]
        out.append({"rule": rule, "severity": sev, "target": target, "message": msg, "evidence": evidence})
    for line in doc.splitlines():
        m = IMG_LINE.match(line)
        if m:
            img = m.group(1).strip()
            if "@sha256:" in img:
                continue
            last = img.split("/")[-1]
            if ":" not in last or last.endswith(":latest"):
                add("K001", img)
    if re.search(r"(?m)^\s+privileged:\s*true\b", doc):
        add("K002", "privileged: true")
    if re.search(r"(?m)^\s+hostPath:\s*$", doc):
        add("K003", "hostPath volume")
    for key in ("hostNetwork", "hostPID", "hostIPC"):
        if re.search(rf"(?m)^\s+{key}:\s*true\b", doc):
            add("K004", f"{key}: true")
    if kind in WORKLOADS and kind != "CronJob":
        has_images = bool(IMG_LINE.search(doc))
        if has_images and not re.search(r"(?m)^\s+limits:\s*$", doc):
            add("K005", "no limits block")
        if has_images and not re.search(r"(?m)^\s+(livenessProbe|readinessProbe):\s*$", doc):
            add("K006", "no livenessProbe or readinessProbe")
    if re.search(r"(?m)^\s+runAsUser:\s*0\b", doc) or re.search(r"(?m)^\s+runAsNonRoot:\s*false\b", doc):
        add("K007", "runAsUser: 0 or runAsNonRoot: false")
    if kind in WORKLOADS and not ns_ok:
        add("K008", "no metadata.namespace")
    if kind == "Pod":
        add("K009", "kind: Pod")
    return out


def main():
    ap = argparse.ArgumentParser(description="Audit Kubernetes YAML manifests for common risks.")
    ap.add_argument("manifests", nargs="+", help="one or more YAML files (multi-document allowed)")
    ap.add_argument("--json", action="store_true", help="emit JSON")
    a = ap.parse_args()
    text, docs = "", 0
    for p in a.manifests:
        try:
            text += "\n---\n" + Path(p).read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            print(f"error: cannot read {p}: {e}", file=sys.stderr)
            sys.exit(2)
    chunks = split_docs(text)
    findings = []
    for i, doc in enumerate(chunks, 1):
        res = audit_doc(i, doc)
        if res is None:
            continue
        docs += 1
        findings.extend(res)
    if docs == 0:
        print("error: no Kubernetes documents with a 'kind:' field found", file=sys.stderr)
        sys.exit(2)
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["target"], f["rule"]))
    if a.json:
        print(json.dumps({"documents": docs, "findings": findings,
                          "by_severity": {s: sum(1 for f in findings if f["severity"] == s)
                                          for s in ("HIGH", "MEDIUM", "LOW")}}, indent=2))
    else:
        print(f"manifests: {docs} document(s), {len(findings)} finding(s)")
        for f in findings:
            print(f"[{f['rule']}] {f['severity']:<6} {f['target']}: {f['message']} ({f['evidence']})")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
