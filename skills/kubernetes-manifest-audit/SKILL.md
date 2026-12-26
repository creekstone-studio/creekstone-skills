---
name: kubernetes-manifest-audit
version: 1.0.0
display_name_en: "Kubernetes Manifest Audit"
displayName: "K8s 清单风险审计器"
description: "Kubernetes manifest auditor for platform and DevOps engineers. Use when you need to audit kubernetes YAML manifests for latest image tags, privileged containers, hostPath mounts, shared host namespaces, missing resource limits or probes, root users, bare Pods and missing namespaces. Parses multi-document YAML as text offline with the Python standard library and reports findings as text or JSON."
description_en: "Audit kubernetes YAML manifests for latest tags, privileged containers, missing limits and bare Pods."
examples_en:
- "Audit these kubernetes manifests before deployment"
- "Find privileged containers and missing resource limits"
- "Kubernetes YAML security check for our helm output"
triggers:
- kubernetes manifest
- k8s yaml audit
- privileged container
- resource limits missing
- kubernetes security check
slug: kubernetes-manifest-audit
summary: "离线审计 Kubernetes YAML：latest 镜像、特权容器、hostPath、缺资源限制与探针、root 运行、裸 Pod、缺命名空间。"
tags: [kubernetes, yaml, security, containers, devops]
license: MIT
---

# Kubernetes Manifest Audit

Splits a YAML stream into documents, reads kind, name and namespace, and applies nine rules K001 to K009 to each workload. Findings carry the resource name and the evidence string such as the offending image or field.

## When to use

- Reviewing rendered manifests before applying them to a cluster.
- Gatekeeping YAML in a CI pipeline without cluster access.
- Auditing manifests copied from tutorials or old projects.

## Usage

```bash
python3 scripts/k8s_manifest_audit.py deploy/*.yaml
python3 scripts/k8s_manifest_audit.py app.yaml --json
python3 scripts/k8s_manifest_audit.py k8s/*.yaml --json
```

## Output

`documents` counts parsed manifests; `findings` lists rule, severity, target like Deployment/api, message and evidence; `by_severity` gives totals.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

A line-based heuristic parser for common manifest shapes, not a Kubernetes schema validator. Anchors, aliases, custom resources and JSON manifests are not resolved.

## 中文速览

离线审计 Kubernetes YAML：latest 镜像、特权容器、hostPath、缺资源限制与探针、root 运行、裸 Pod、缺命名空间。
