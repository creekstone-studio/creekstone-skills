---
name: k8s-manifest-check
version: 1.0.0
display_name_en: "K8s Manifest Check"
displayName: "Kubernetes Manifest 安全基线检查器"
description: "Audit Kubernetes YAML manifests offline against a practical security baseline without kubectl, kubeval or PyYAML. A compact indentation parser supports multi-document files and checks workloads for privileged mode, host namespace sharing, floating or untagged images, missing resource limits and probes, running as root, dangerous Linux capabilities, hostPath volumes and plaintext Secret stringData. Read-only, JSON output for CI."
description_en: "Offline Kubernetes manifest security baseline audit for Pods and Deployments."
examples_en:
- "Check this Kubernetes deployment manifest for security misconfigurations"
- "Find privileged containers, latest tags and hostPath mounts in our YAML"
- "Audit manifests for missing resource limits and plaintext Secrets"
triggers:
- k8s manifest check
- kubernetes security audit
- yaml pod lint
- deployment security check
slug: k8s-security-check
summary: "离线检查 K8s YAML：privileged、hostNetwork、latest 镜像、资源限额与明文 Secret。"
tags: [kubernetes, security, yaml, devops]
license: MIT
---

# K8s Manifest Check

A read-only, offline baseline checker for Kubernetes YAML manifests. It needs no cluster access and no external parser: a compact indentation parser handles multi-document files separated by `---`, mappings, lists and `- key: value` list items.

Workload kinds covered: `Deployment`, `StatefulSet`, `DaemonSet`, `Job`, `CronJob`, `Pod`, plus `Secret`. Rules: `K001` privileged container, `K002` hostNetwork/hostPID/hostIPC, `K003` `:latest` or untagged image, `K004` no resource limits, `K005` no liveness or readiness probe, `K006` root user or `runAsNonRoot: false`, `K007` allowPrivilegeEscalation, `K008` hostPath volume, `K010` plaintext Secret `stringData`, `K012` dangerous added capabilities (`SYS_ADMIN`, `ALL`, `NET_ADMIN`, `SYS_PTRACE`), and `K000` structural errors.

## When to use

- Reviewing a manifest before `kubectl apply`, especially in a PR.
- Scanning a Helm-rendered output directory for obvious security regressions.
- Enforcing a minimum baseline in CI when full policy engines are not available.

## Usage

```bash
python3 scripts/k8s_check.py deployment.yaml
python3 scripts/k8s_check.py manifests/ --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings |
| 1 | at least one finding |
| 2 | path not found or read error |

## Limits

The indentation parser covers common manifest style, not the full YAML specification: anchors, merge keys, flow-style nested mappings and multi-line folded strings are not expanded. It checks static fields only and does not evaluate RBAC, admission policies or actual cluster state.

## 中文速览

零依赖离线检查 Kubernetes YAML 清单（支持 `---` 多文档）：privileged、hostNetwork/PID/IPC、latest 或无 tag 镜像、缺资源限额与探针、root 运行、危险 capabilities、hostPath 与明文 Secret；只读、支持目录与 `--json`。
