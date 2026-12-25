# Showcase — Host networking, floating tag and privileged container

Offline Kubernetes security baseline with a compact indentation parser.

```bash
python3 scripts/k8s_check.py deploy.yaml
```

```text
files=1 documents=1 findings=5
  [HIGH] K002 <demo>/deploy.yaml#1 Deployment/api shares host network/PID/IPC namespace
  [HIGH] K003 <demo>/deploy.yaml#1 Deployment/api:app uses floating or untagged image 'repo/app:latest'
  [HIGH] K001 <demo>/deploy.yaml#1 Deployment/api:app runs privileged
  [MEDIUM] K004 <demo>/deploy.yaml#1 Deployment/api:app has no resource limits
  [LOW] K005 <demo>/deploy.yaml#1 Deployment/api:app has no liveness or readiness probe
```
