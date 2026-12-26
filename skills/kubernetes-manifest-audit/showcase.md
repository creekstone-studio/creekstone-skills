# Showcase — Deployment and bare Pod with common manifest risks

Flags latest tags, privileged mode, missing limits and probes, hostPath and bare Pods.

```bash
python3 scripts/k8s_manifest_audit.py manifests.yaml
```

```text
manifests: 2 document(s), 10 finding(s)
[K001] HIGH   Deployment/web: image uses :latest or an implicit latest tag (nginx:latest)
[K002] HIGH   Deployment/web: privileged container (privileged: true)
[K003] HIGH   Pod/debug: hostPath volume mounted (hostPath volume)
[K005] MEDIUM Deployment/web: containers without resource limits (no limits block)
[K004] MEDIUM Pod/debug: host namespace shared (hostNetwork/hostPID/hostIPC) (hostNetwork: true)
[K005] MEDIUM Pod/debug: containers without resource limits (no limits block)
[K009] MEDIUM Pod/debug: bare Pod manifest; prefer a controller (kind: Pod)
[K006] LOW    Deployment/web: workload without liveness/readiness probes (no livenessProbe or readinessProbe)
[K006] LOW    Pod/debug: workload without liveness/readiness probes (no livenessProbe or readinessProbe)
[K008] LOW    Pod/debug: workload has no explicit metadata.namespace (no metadata.namespace)
```
