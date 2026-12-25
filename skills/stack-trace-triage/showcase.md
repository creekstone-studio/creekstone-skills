# Showcase — Cluster repeated tracebacks by exception and top application frame

Separates library frames from application frames and prints debugging hypotheses.

```bash
python3 scripts/trace_triage.py app.log
```

```text
Stack trace triage: 2 exceptions, 3 frames, 1 clusters
  x2 ValueError @ app/src/service.py:load_user
  - Reproduce ValueError at app/src/service.py:load_user with the exact input that triggered it
  - Check the error message 'bad id' against recent config or data changes
```
