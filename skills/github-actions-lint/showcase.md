# Showcase — Floating action ref, write-all permissions and a printed secret

High-signal CI security checks with line numbers and severity.

```bash
python3 scripts/actions_lint.py .github/workflows/ci.yml
```

```text
files=1 errors=3 warnings=1
  ci.yml:L3 [error  ] A004 permissions: write-all grants excessive GITHUB_TOKEN scope
  ci.yml:L8 [error  ] A002 uses 'actions/checkout@main' tracks a floating branch
  ci.yml:L9 [error  ] A005 run step prints a secret expression to the workflow log
  ci.yml:L1 [warning] A003 no job-level timeout-minutes; stuck jobs can burn the full runner limit
  ci.yml:L1 [info   ] A007 no concurrency group; duplicate runs are not cancelled
```
